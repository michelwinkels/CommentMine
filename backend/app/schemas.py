from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from app.models import SourceType, BusinessModel, OpportunityStatus


# ---------- Source ----------
class SourceCreate(BaseModel):
    name: str
    source_type: SourceType
    url: Optional[str] = None
    config: Optional[str] = None  # JSON string


class SourceOut(BaseModel):
    id: int
    name: str
    source_type: SourceType
    url: Optional[str]
    config: Optional[str]
    active: bool
    last_scraped: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------- RawComment ----------
class CommentOut(BaseModel):
    id: int
    source_id: int
    source_name: Optional[str] = None
    external_id: str
    content: str
    author: Optional[str]
    url: Optional[str]
    upvotes: int
    parent_title: Optional[str]
    timestamp: Optional[datetime]
    scraped_at: datetime

    model_config = {"from_attributes": True}


# ---------- Opportunity ----------
class OpportunityBase(BaseModel):
    title: str
    problem_statement: str
    volume: int = 1
    sentiment_score: float = Field(0.0, ge=-1.0, le=1.0)
    urgency_score: float = Field(0.0, ge=0.0, le=1.0)
    confidence_score: float = Field(0.0, ge=0.0, le=1.0)
    willingness_to_pay: Optional[str] = None
    competitors: Optional[str] = None
    competitor_weaknesses: Optional[str] = None
    recommended_business_model: BusinessModel = BusinessModel.unknown
    target_audience: Optional[str] = None
    category: Optional[str] = None


class OpportunityCreate(OpportunityBase):
    pass


class OpportunityOut(OpportunityBase):
    id: int
    status: OpportunityStatus
    total_score: float
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class OpportunityDetail(OpportunityOut):
    comments: list[CommentOut] = []


class OpportunityUpdate(BaseModel):
    status: Optional[OpportunityStatus] = None
    title: Optional[str] = None
    category: Optional[str] = None


# ---------- Analytics ----------
class DashboardStats(BaseModel):
    total_opportunities: int
    new_this_week: int
    avg_sentiment: float
    avg_urgency: float
    total_comments_scraped: int
    top_categories: list[dict]
    top_sources: list[dict]
    score_distribution: list[dict]


# ---------- Scrape ----------
class ScrapeRequest(BaseModel):
    subreddits: list[str] = Field(
        default=[
            "SaaS", "startups", "Entrepreneur", "AppIdeas",
            "SomebodyMakeThis", "indiehackers", "smallbusiness",
            "Lightbulb", "startup_ideas",
        ],
        description="Subreddits to scrape",
    )
    limit: int = Field(default=100, ge=1, le=500)
    niche: Optional[str] = Field(default=None, description="Niche key to use for targeted scraping")


class ScrapeResult(BaseModel):
    comments_scraped: int
    source: str
    duration_seconds: float


class ScrapeUrlRequest(BaseModel):
    url: str = Field(..., description="Reddit URL to scrape (post or subreddit)")


class ScrapeUrlResult(BaseModel):
    comments_scraped: int
    url_type: Optional[str] = None
    subreddit: Optional[str] = None
    post_title: Optional[str] = None
    error: Optional[str] = None
    duration_seconds: float


class AnalyzeRequest(BaseModel):
    max_comments: int = Field(default=50, ge=1, le=2000)


class AnalyzeResult(BaseModel):
    comments_analyzed: int
    opportunities_found: int
    opportunities_updated: int
    duration_seconds: float
