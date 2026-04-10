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

# Signal keywords — expansive list for catching real product-wish signals
SIGNAL_KEYWORDS = [
    # Direct wishes
    "i wish", "if only", "why isn't there", "why doesn't", "why can't",
    "someone should make", "somebody make", "someone needs to build",
    "please someone build", "there should be", "wish there was",
    "dream product", "dream tool", "dream app",
    # Willingness to pay
    "would pay for", "i'd pay", "shut up and take my money", "take my money",
    "willing to pay", "gladly pay", "i'd subscribe", "worth paying",
    # Searching for solutions
    "is there an app", "is there a tool", "is there a service",
    "is there a platform", "is there software", "is there anything",
    "looking for a", "looking for an", "looking for something",
    "need a tool", "need a solution", "need something", "need an app",
    "does anyone know", "can anyone recommend", "any recommendations",
    "best tool for", "best app for", "best way to",
    # Frustration signals
    "frustrated with", "hate that", "annoyed by", "tired of",
    "sick of", "fed up", "drives me crazy", "worst part",
    "pain point", "so annoying", "killing me",
    # Gap signals
    "can't find", "doesn't exist", "nothing works", "no good solution",
    "tried everything", "market gap", "no alternative", "gap in",
    "nobody makes", "why does nobody", "underserved",
    # Product/startup ideas
    "app idea", "startup idea", "business idea", "product idea",
    "saas idea", "build this", "someone build", "would use",
    "i would use", "we need", "the world needs",
    # Comparison/switching signals
    "switching from", "alternative to", "better than", "cheaper than",
    "simpler than", "easier than", "replacement for",
]

# Subreddits specifically about ideas — accept ALL posts (no keyword filter)
IDEA_SUBREDDITS = {
    "somebodymakethis", "appideas", "lightbulb", "startup_ideas",
    "ineedthis", "productideas",
}


def _contains_signal(text: str, subreddit: str = "") -> bool:
    """Check if text contains product-wish signals.
    For idea-specific subreddits, accept all posts."""
    if subreddit.lower() in IDEA_SUBREDDITS:
        return True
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
        """Scrape a subreddit for comments AND posts containing product-wish signals.
        Returns count of new items saved."""
        if self.use_praw:
            return self._scrape_with_praw(db, subreddit_name, limit)
        return await self._scrape_with_json_api(db, subreddit_name, limit)

    def _scrape_with_praw(self, db: Session, subreddit_name: str, limit: int) -> int:
        subreddit = self.reddit.subreddit(subreddit_name)
        count = 0

        for submission in subreddit.hot(limit=limit):
            # Also check POST selftext for signals
            if submission.selftext and len(submission.selftext) >= 30:
                combined_text = f"{submission.title} {submission.selftext}"
                if _contains_signal(combined_text, subreddit_name):
                    ext_id = f"reddit_post_{submission.id}"
                    existing = db.query(RawComment).filter(
                        RawComment.external_id == ext_id
                    ).first()
                    if not existing:
                        raw = RawComment(
                            source_id=self._ensure_source(db, subreddit_name).id,
                            external_id=ext_id,
                            content=f"[Post] {submission.selftext[:5000]}",
                            author=str(submission.author) if submission.author else None,
                            url=f"https://reddit.com{submission.permalink}",
                            upvotes=submission.score,
                            parent_title=submission.title[:500],
                            timestamp=datetime.datetime.utcfromtimestamp(submission.created_utc),
                        )
                        db.add(raw)
                        count += 1

            submission.comments.replace_more(limit=0)
            for comment in submission.comments.list():
                if not comment.body or len(comment.body) < 30:
                    continue
                if not _contains_signal(comment.body, subreddit_name):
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
        logger.info(f"Scraped {count} new signal items from r/{subreddit_name}")
        return count

    async def _scrape_with_json_api(
        self, db: Session, subreddit_name: str, limit: int
    ) -> int:
        """Fallback: use Reddit's public JSON endpoints (no auth needed).
        Scrapes hot + new + top to maximize coverage."""
        count = 0
        headers = {"User-Agent": settings.reddit_user_agent}
        source = self._ensure_source(db, subreddit_name)
        per_sort = min(limit // 3 + 1, 25)

        sort_methods = ["hot", "new", "top"]

        async with httpx.AsyncClient(follow_redirects=True) as client:
            seen_post_ids = set()

            for sort in sort_methods:
                extra = "&t=month" if sort == "top" else ""
                url = f"https://www.reddit.com/r/{subreddit_name}/{sort}.json?limit={per_sort}{extra}"

                try:
                    resp = await client.get(url, headers=headers, timeout=15)
                    if resp.status_code == 429:
                        logger.warning(f"Rate limited on r/{subreddit_name}/{sort}, pausing...")
                        await _rate_limit(3.0)
                        continue
                    if resp.status_code != 200:
                        logger.warning(f"Reddit JSON API returned {resp.status_code} for r/{subreddit_name}/{sort}")
                        continue
                except Exception as e:
                    logger.warning(f"Failed to fetch r/{subreddit_name}/{sort}: {e}")
                    continue

                data = resp.json()
                posts = data.get("data", {}).get("children", [])

                for post in posts:
                    post_data = post.get("data", {})
                    post_id = post_data.get("id")
                    if not post_id or post_id in seen_post_ids:
                        continue
                    seen_post_ids.add(post_id)
                    post_title = post_data.get("title", "")
                    selftext = post_data.get("selftext", "")
                    post_permalink = post_data.get("permalink", "")

                    # Save POST itself if it contains a signal
                    is_idea_sub = subreddit_name.lower() in IDEA_SUBREDDITS
                    combined = f"{post_title} {selftext}"
                    # For idea subreddits: save post if title+selftext >= 20 chars
                    # For other subs: require selftext >= 30 chars + signal match
                    has_content = (is_idea_sub and len(combined.strip()) >= 20) or (selftext and len(selftext) >= 30)
                    if has_content and _contains_signal(combined, subreddit_name):
                        ext_id = f"reddit_post_{post_id}"
                        existing = db.query(RawComment).filter(
                            RawComment.external_id == ext_id
                        ).first()
                        if not existing:
                            created_utc = post_data.get("created_utc")
                            post_content = selftext[:5000] if selftext else post_title
                            raw = RawComment(
                                source_id=source.id,
                                external_id=ext_id,
                                content=f"[Post] {post_content}",
                                author=post_data.get("author"),
                                url=f"https://reddit.com{post_permalink}",
                                upvotes=post_data.get("score", 0),
                                parent_title=post_title[:500],
                                timestamp=(
                                    datetime.datetime.utcfromtimestamp(created_utc)
                                    if created_utc else None
                                ),
                            )
                            db.add(raw)
                            count += 1

                    # Fetch comments for this post
                    comments_url = f"https://www.reddit.com/r/{subreddit_name}/comments/{post_id}.json?limit=50&sort=top"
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
                    min_len = 10 if is_idea_sub else 20
                    for c in comments:
                        cdata = c.get("data", {})
                        body = cdata.get("body", "")
                        if not body or len(body) < min_len:
                            continue
                        if not _contains_signal(body, subreddit_name):
                            continue

                        ext_id = f"reddit_{cdata.get('id', '')}"
                        existing = db.query(RawComment).filter(
                            RawComment.external_id == ext_id
                        ).first()
                        if existing:
                            continue

                        created_utc = cdata.get("created_utc")
                        raw = RawComment(
                            source_id=source.id,
                            external_id=ext_id,
                            content=body[:5000],
                            author=cdata.get("author"),
                            url=f"https://reddit.com{cdata.get('permalink', '')}",
                            upvotes=cdata.get("score", 0),
                            parent_title=post_title[:500],
                            timestamp=(
                                datetime.datetime.utcfromtimestamp(created_utc)
                                if created_utc else None
                            ),
                        )
                        db.add(raw)
                        count += 1

                await _rate_limit()

        db.commit()
        logger.info(f"Scraped {count} new signal items from r/{subreddit_name} (JSON API)")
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


async def _rate_limit(min_delay: float = 1.0):
    """Simple rate limiter for Reddit JSON API."""
    global _last_request_time
    now = time.time()
    diff = now - _last_request_time
    if diff < min_delay:
        import asyncio
        await asyncio.sleep(min_delay - diff)
    _last_request_time = time.time()
