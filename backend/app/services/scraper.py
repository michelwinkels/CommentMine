"""Reddit scraper service using PRAW + fallback to public JSON API."""

import datetime
import json
import logging
import time
from typing import Optional

import httpx
from sqlalchemy.orm import Session

from app.config import settings
from app.models import RawComment, Source, SourceType

logger = logging.getLogger(__name__)

# Signal keywords that indicate unmet product needs
SIGNAL_KEYWORDS = [
    "i wish", "why isn't there", "why doesn't", "someone should make",
    "somebody make", "would pay for", "i'd pay", "shut up and take my money",
    "is there an app", "is there a tool", "looking for a", "need a tool",
    "frustrated with", "hate that", "can't find", "doesn't exist",
    "if only there was", "dream product", "willing to pay", "take my money",
    "no good solution", "nothing works", "tried everything", "market gap",
    "why can't i", "there should be", "please someone build",
]


def _contains_signal(text: str) -> bool:
    """Check if text contains any product-wish signals."""
    lower = text.lower()
    return any(kw in lower for kw in SIGNAL_KEYWORDS)


class RedditScraper:
    """Scrapes Reddit using PRAW (authenticated) or public JSON API (unauthenticated)."""

    def __init__(self):
        self.use_praw = bool(settings.reddit_client_id and settings.reddit_client_secret)
        self.reddit = None
        if self.use_praw:
            try:
                import praw
                self.reddit = praw.Reddit(
                    client_id=settings.reddit_client_id,
                    client_secret=settings.reddit_client_secret,
                    user_agent=settings.reddit_user_agent,
                )
                logger.info("Reddit PRAW client initialized")
            except Exception as e:
                logger.warning(f"PRAW init failed, falling back to JSON API: {e}")
                self.use_praw = False

    async def scrape_subreddit(
        self, db: Session, subreddit_name: str, limit: int = 100
    ) -> int:
        """Scrape a subreddit for comments containing product-wish signals.
        Returns count of new comments saved."""
        if self.use_praw:
            return self._scrape_with_praw(db, subreddit_name, limit)
        return await self._scrape_with_json_api(db, subreddit_name, limit)

    def _scrape_with_praw(self, db: Session, subreddit_name: str, limit: int) -> int:
        subreddit = self.reddit.subreddit(subreddit_name)
        count = 0

        for submission in subreddit.hot(limit=limit):
            submission.comments.replace_more(limit=0)
            for comment in submission.comments.list():
                if not comment.body or len(comment.body) < 30:
                    continue
                if not _contains_signal(comment.body):
                    continue

                existing = db.query(RawComment).filter(
                    RawComment.external_id == f"reddit_{comment.id}"
                ).first()
                if existing:
                    continue

                raw = RawComment(
                    source_id=self._ensure_source(db, subreddit_name).id,
                    external_id=f"reddit_{comment.id}",
                    content=comment.body[:5000],
                    author=str(comment.author) if comment.author else None,
                    url=f"https://reddit.com{comment.permalink}",
                    upvotes=comment.score,
                    parent_title=submission.title[:500],
                    timestamp=datetime.datetime.utcfromtimestamp(comment.created_utc),
                )
                db.add(raw)
                count += 1

        db.commit()
        logger.info(f"Scraped {count} new signal comments from r/{subreddit_name}")
        return count

    async def _scrape_with_json_api(
        self, db: Session, subreddit_name: str, limit: int
    ) -> int:
        """Fallback: use Reddit's public JSON endpoints (no auth needed)."""
        count = 0
        url = f"https://www.reddit.com/r/{subreddit_name}/hot.json?limit={min(limit, 25)}"
        headers = {"User-Agent": settings.reddit_user_agent}

        async with httpx.AsyncClient() as client:
            resp = await client.get(url, headers=headers, timeout=15)
            if resp.status_code != 200:
                logger.error(f"Reddit JSON API returned {resp.status_code} for r/{subreddit_name}")
                return 0

            data = resp.json()
            posts = data.get("data", {}).get("children", [])

            for post in posts:
                post_data = post.get("data", {})
                post_id = post_data.get("id")
                post_title = post_data.get("title", "")

                # Fetch comments for this post
                comments_url = f"https://www.reddit.com/r/{subreddit_name}/comments/{post_id}.json?limit=50"
                await _rate_limit()
                try:
                    cresp = await client.get(comments_url, headers=headers, timeout=15)
                    if cresp.status_code != 200:
                        continue
                    comment_data = cresp.json()
                except Exception:
                    continue

                if len(comment_data) < 2:
                    continue

                comments = comment_data[1].get("data", {}).get("children", [])
                for c in comments:
                    cdata = c.get("data", {})
                    body = cdata.get("body", "")
                    if not body or len(body) < 30:
                        continue
                    if not _contains_signal(body):
                        continue

                    ext_id = f"reddit_{cdata.get('id', '')}"
                    existing = db.query(RawComment).filter(
                        RawComment.external_id == ext_id
                    ).first()
                    if existing:
                        continue

                    created_utc = cdata.get("created_utc")
                    raw = RawComment(
                        source_id=self._ensure_source(db, subreddit_name).id,
                        external_id=ext_id,
                        content=body[:5000],
                        author=cdata.get("author"),
                        url=f"https://reddit.com{cdata.get('permalink', '')}",
                        upvotes=cdata.get("score", 0),
                        parent_title=post_title[:500],
                        timestamp=(
                            datetime.datetime.utcfromtimestamp(created_utc)
                            if created_utc
                            else None
                        ),
                    )
                    db.add(raw)
                    count += 1

        db.commit()
        logger.info(f"Scraped {count} new signal comments from r/{subreddit_name} (JSON API)")
        return count

    def _ensure_source(self, db: Session, subreddit_name: str) -> Source:
        """Get or create a Source record for this subreddit."""
        source = db.query(Source).filter(
            Source.name == f"r/{subreddit_name}",
            Source.source_type == SourceType.reddit,
        ).first()
        if not source:
            source = Source(
                name=f"r/{subreddit_name}",
                source_type=SourceType.reddit,
                url=f"https://reddit.com/r/{subreddit_name}",
                config=json.dumps({"subreddit": subreddit_name}),
            )
            db.add(source)
            db.commit()
            db.refresh(source)
        return source


_last_request_time = 0.0


async def _rate_limit():
    """Simple rate limiter: 1 request per second for Reddit JSON API."""
    global _last_request_time
    now = time.time()
    diff = now - _last_request_time
    if diff < 1.0:
        import asyncio
        await asyncio.sleep(1.0 - diff)
    _last_request_time = time.time()
