"""Dashboard analytics and pipeline trigger endpoints."""

import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import Opportunity, RawComment, Source
from app.schemas import (
    DashboardStats, ScrapeRequest, ScrapeResult,
    ScrapeUrlRequest, ScrapeUrlResult,
    AnalyzeRequest, AnalyzeResult,
)
from app.services.scraper import RedditScraper, NICHE_CONFIGS, get_niche_list
from app.services.analyzer import analyze_unprocessed_comments
from app.services.seed import seed_demo_data

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/niches")
def list_niches():
    """Return available niches for the scrape UI."""
    return get_niche_list()


@router.get("/analytics/dashboard", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Opportunity.id)).scalar() or 0

    week_ago = datetime.datetime.utcnow() - datetime.timedelta(days=7)
    new_this_week = (
        db.query(func.count(Opportunity.id))
        .filter(Opportunity.created_at >= week_ago)
        .scalar() or 0
    )

    avg_sentiment = db.query(func.avg(Opportunity.sentiment_score)).scalar() or 0.0
    avg_urgency = db.query(func.avg(Opportunity.urgency_score)).scalar() or 0.0
    total_comments = db.query(func.count(RawComment.id)).scalar() or 0

    # Top categories
    cat_rows = (
        db.query(Opportunity.category, func.count(Opportunity.id).label("count"))
        .filter(Opportunity.category.isnot(None))
        .group_by(Opportunity.category)
        .order_by(func.count(Opportunity.id).desc())
        .limit(10)
        .all()
    )
    top_categories = [{"name": r[0], "count": r[1]} for r in cat_rows]

    # Top sources
    src_rows = (
        db.query(Source.name, func.count(RawComment.id).label("count"))
        .join(RawComment, RawComment.source_id == Source.id)
        .group_by(Source.name)
        .order_by(func.count(RawComment.id).desc())
        .limit(10)
        .all()
    )
    top_sources = [{"name": r[0], "count": r[1]} for r in src_rows]

    # Score distribution (buckets of 10)
    score_dist = []
    for bucket_start in range(0, 100, 10):
        bucket_end = bucket_start + 10
        count = (
            db.query(func.count(Opportunity.id))
            .filter(
                Opportunity.total_score >= bucket_start,
                Opportunity.total_score < bucket_end,
            )
            .scalar() or 0
        )
        score_dist.append({"range": f"{bucket_start}-{bucket_end}", "count": count})

    return DashboardStats(
        total_opportunities=total,
        new_this_week=new_this_week,
        avg_sentiment=round(float(avg_sentiment), 2),
        avg_urgency=round(float(avg_urgency), 2),
        total_comments_scraped=total_comments,
        top_categories=top_categories,
        top_sources=top_sources,
        score_distribution=score_dist,
    )


@router.post("/scrape/reddit", response_model=ScrapeResult)
async def scrape_reddit(request: ScrapeRequest, db: Session = Depends(get_db)):
    import time
    start = time.time()
    scraper = RedditScraper()
    total = 0

    # If niche is specified, override subreddits and add search queries
    subreddits = request.subreddits
    search_queries: list[str] | None = None
    if request.niche and request.niche in NICHE_CONFIGS:
        niche_cfg = NICHE_CONFIGS[request.niche]
        subreddits = niche_cfg["subreddits"]
        search_queries = niche_cfg.get("search_queries") or None

    for sub in subreddits:
        total += await scraper.scrape_subreddit(
            db, sub, limit=request.limit, search_queries=search_queries
        )
    return ScrapeResult(
        comments_scraped=total,
        source="reddit",
        duration_seconds=round(time.time() - start, 2),
    )


@router.post("/scrape/url", response_model=ScrapeUrlResult)
async def scrape_url(request: ScrapeUrlRequest, db: Session = Depends(get_db)):
    """Scrape a specific Reddit URL (post or subreddit)."""
    import time
    start = time.time()
    scraper = RedditScraper()
    result = await scraper.scrape_url(db, request.url)
    return ScrapeUrlResult(
        duration_seconds=round(time.time() - start, 2),
        **result,
    )


@router.post("/analyze", response_model=AnalyzeResult)
async def run_analysis(request: AnalyzeRequest, db: Session = Depends(get_db)):
    result = await analyze_unprocessed_comments(db, max_comments=request.max_comments)
    return AnalyzeResult(**result)


@router.post("/seed")
def seed_data(db: Session = Depends(get_db)):
    """Seed the database with realistic demo data."""
    return seed_demo_data(db)
