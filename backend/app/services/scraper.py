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

# ---------- Niche configurations ----------
NICHE_CONFIGS: dict[str, dict] = {
    "saas": {
        "label": "SaaS & Software",
        "subreddits": ["SaaS", "startups", "indiehackers", "startup_ideas", "microsaas"],
        "search_queries": ["saas idea", "software tool", "build a saas", "saas problem", "subscription software"],
    },
    "ecommerce": {
        "label": "E-commerce & Retail",
        "subreddits": ["ecommerce", "shopify", "FulfillmentByAmazon", "dropship", "Etsy"],
        "search_queries": ["ecommerce problem", "online store pain", "shopify issue", "selling online", "dropshipping"],
    },
    "health": {
        "label": "Health & Fitness",
        "subreddits": ["HealthIT", "fitnessindustry", "supplements", "nutrition", "wellness"],
        "search_queries": ["health app", "fitness tool", "wellness startup", "health tracking", "patient portal"],
    },
    "fintech": {
        "label": "FinTech & Finance",
        "subreddits": ["fintech", "personalfinance", "smallbusiness", "Bookkeeping", "tax"],
        "search_queries": ["fintech idea", "finance app", "invoicing problem", "payment tool", "accounting software"],
    },
    "education": {
        "label": "Education & Learning",
        "subreddits": ["edtech", "learnprogramming", "languagelearning", "OnlineEducation", "Teachers"],
        "search_queries": ["edtech idea", "learning platform", "course builder", "education app", "tutoring tool"],
    },
    "realestate": {
        "label": "Real Estate & PropTech",
        "subreddits": ["realestateinvesting", "Landlord", "realestatetechnology", "CommercialRealEstate", "proptech"],
        "search_queries": ["proptech idea", "real estate tool", "property management", "landlord software", "tenant app"],
    },
    "food": {
        "label": "Food & Restaurants",
        "subreddits": ["restaurateur", "foodtrucks", "KitchenConfidential", "foodstartups", "BarOwners"],
        "search_queries": ["restaurant software", "food delivery problem", "kitchen management", "menu app", "food startup"],
    },
    "marketing": {
        "label": "Marketing & Growth",
        "subreddits": ["marketing", "SEO", "socialmedia", "PPC", "GrowthHacking"],
        "search_queries": ["marketing tool", "seo problem", "social media automation", "lead generation", "growth hack"],
    },
    "freelancing": {
        "label": "Freelancing & Remote Work",
        "subreddits": ["freelance", "upwork", "digitalnomad", "WorkOnline", "remotework"],
        "search_queries": ["freelance tool", "client management", "invoicing freelancer", "remote work problem", "freelance platform"],
    },
    "ai": {
        "label": "AI & Automation",
        "subreddits": ["artificial", "MachineLearning", "ChatGPT", "AutomateYourself", "ArtificialInteligence"],
        "search_queries": ["ai tool idea", "automation problem", "ai startup", "llm application", "ai workflow"],
    },
    "general": {
        "label": "General (all startup subs)",
        "subreddits": [
            "SaaS", "startups", "Entrepreneur", "AppIdeas",
            "SomebodyMakeThis", "indiehackers", "smallbusiness",
            "Lightbulb", "startup_ideas",
        ],
        "search_queries": [],
    },
}


def get_niche_list() -> list[dict]:
    """Return list of available niches for the frontend."""
    return [{"key": k, "label": v["label"]} for k, v in NICHE_CONFIGS.items()]


def _contains_signal(text: str, subreddit: str = "") -> bool:
    """Check if text contains product-wish signals.
    For idea-specific subreddits, accept all posts."""
    if subreddit.lower() in IDEA_SUBREDDITS:
        return True
    lower = text.lower()
    return any(kw in lower for kw in SIGNAL_KEYWORDS)


def parse_reddit_url(url: str) -> dict:
    """Parse a Reddit URL and return type + identifiers.
    Supports:
      - Post URLs: reddit.com/r/{sub}/comments/{id}/...
      - Subreddit URLs: reddit.com/r/{sub}
    Returns dict with 'type' ('post' | 'subreddit'), 'subreddit', and optionally 'post_id'.
    """
    import re
    url = url.strip().rstrip("/")
    # Normalize old.reddit, www.reddit, etc.
    url = re.sub(r"https?://(old\.|www\.|new\.)?reddit\.com", "https://www.reddit.com", url)

    # Post URL: /r/{sub}/comments/{post_id}/...
    m = re.search(r"/r/([^/]+)/comments/([^/]+)", url)
    if m:
        return {"type": "post", "subreddit": m.group(1), "post_id": m.group(2)}

    # Subreddit URL: /r/{sub}
    m = re.search(r"/r/([^/]+)", url)
    if m:
        return {"type": "subreddit", "subreddit": m.group(1)}

    return {"type": "unknown"}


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
        self, db: Session, subreddit_name: str, limit: int = 100,
        search_queries: list[str] | None = None,
    ) -> int:
        """Scrape a subreddit for comments AND posts containing product-wish signals.
        Optionally also searches within the subreddit for niche-specific queries.
        Returns count of new items saved."""
        if self.use_praw:
            return self._scrape_with_praw(db, subreddit_name, limit)
        return await self._scrape_with_json_api(db, subreddit_name, limit, search_queries)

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
        self, db: Session, subreddit_name: str, limit: int,
        search_queries: list[str] | None = None,
    ) -> int:
        """Fallback: use Reddit's public JSON endpoints (no auth needed).
        Scrapes hot + new + top to maximize coverage.
        If search_queries provided, also searches within the subreddit."""
        count = 0
        headers = {"User-Agent": settings.reddit_user_agent}
        source = self._ensure_source(db, subreddit_name)
        per_sort = min(limit // 3 + 1, 25)

        sort_methods = ["hot", "new", "top"]

        # Build list of URLs to fetch: sort-based + search-based
        fetch_urls: list[str] = []
        for sort in sort_methods:
            extra = "&t=month" if sort == "top" else ""
            fetch_urls.append(
                f"https://www.reddit.com/r/{subreddit_name}/{sort}.json?limit={per_sort}{extra}"
            )
        # Add search queries for niche-targeted scraping
        if search_queries:
            per_query = min(limit // len(search_queries) + 1, 15)
            for query in search_queries[:5]:  # max 5 queries
                encoded_q = query.replace(" ", "+")
                fetch_urls.append(
                    f"https://www.reddit.com/r/{subreddit_name}/search.json?q={encoded_q}&restrict_sr=on&sort=relevance&t=year&limit={per_query}"
                )

        async with httpx.AsyncClient(follow_redirects=True) as client:
            seen_post_ids = set()
            blocked_count = 0

            for url in fetch_urls:
                # Skip remaining URLs if Reddit is consistently blocking
                if blocked_count >= 5:
                    logger.info(f"Skipping remaining URLs for r/{subreddit_name} — Reddit rate limiting")
                    break

                try:
                    resp = await client.get(url, headers=headers, timeout=15)
                    _track_response(resp.status_code)
                    if resp.status_code == 429:
                        logger.warning(f"Rate limited on r/{subreddit_name}, pausing...")
                        await _rate_limit(3.0)
                        blocked_count += 1
                        continue
                    if resp.status_code != 200:
                        if resp.status_code == 403:
                            blocked_count += 1
                        logger.warning(f"Reddit returned {resp.status_code} for {url.split('?')[0].split('reddit.com')[1]}")
                        continue
                except Exception as e:
                    logger.warning(f"Failed to fetch {url}: {e}")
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
                        _track_response(cresp.status_code)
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

    async def scrape_url(self, db: Session, url: str) -> dict:
        """Scrape a specific Reddit URL (post or subreddit).
        Returns dict with counts and info."""
        parsed = parse_reddit_url(url)
        if parsed["type"] == "unknown":
            return {"error": "Could not parse Reddit URL. Use a post or subreddit URL.", "comments_scraped": 0}

        if parsed["type"] == "subreddit":
            count = await self.scrape_subreddit(db, parsed["subreddit"], limit=50)
            return {
                "comments_scraped": count,
                "subreddit": parsed["subreddit"],
                "url_type": "subreddit",
            }

        # It's a post URL — scrape that specific post + its comments
        return await self._scrape_single_post(db, parsed["subreddit"], parsed["post_id"])

    async def _scrape_single_post(self, db: Session, subreddit_name: str, post_id: str) -> dict:
        """Scrape a single Reddit post and all its comments (no signal filter)."""
        headers = {"User-Agent": settings.reddit_user_agent}
        source = self._ensure_source(db, subreddit_name)
        count = 0

        post_url = f"https://www.reddit.com/r/{subreddit_name}/comments/{post_id}.json?limit=200&sort=top"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            try:
                resp = await client.get(post_url, headers=headers, timeout=15)
                if resp.status_code != 200:
                    return {"error": f"Reddit returned {resp.status_code}", "comments_scraped": 0}
                data = resp.json()
            except Exception as e:
                return {"error": str(e), "comments_scraped": 0}

        if not data or len(data) < 1:
            return {"error": "No data returned", "comments_scraped": 0}

        # Save the post itself
        post_data = data[0].get("data", {}).get("children", [{}])[0].get("data", {})
        post_title = post_data.get("title", "")
        selftext = post_data.get("selftext", "")
        post_permalink = post_data.get("permalink", "")

        if selftext and len(selftext) >= 20:
            ext_id = f"reddit_post_{post_id}"
            existing = db.query(RawComment).filter(RawComment.external_id == ext_id).first()
            if not existing:
                created_utc = post_data.get("created_utc")
                raw = RawComment(
                    source_id=source.id,
                    external_id=ext_id,
                    content=f"[Post] {selftext[:5000]}",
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

        # Save all comments (no signal filter — user explicitly chose this URL)
        if len(data) >= 2:
            comments = data[1].get("data", {}).get("children", [])
            count += self._save_comments_recursive(db, source, comments, post_title)

        db.commit()
        logger.info(f"Scraped {count} items from Reddit post {post_id}")
        return {
            "comments_scraped": count,
            "subreddit": subreddit_name,
            "post_title": post_title[:200],
            "url_type": "post",
        }

    def _save_comments_recursive(
        self, db: Session, source: Source, children: list, post_title: str, depth: int = 0
    ) -> int:
        """Recursively save comments from a Reddit post. No signal filter."""
        if depth > 5:
            return 0
        count = 0
        for c in children:
            if c.get("kind") != "t1":
                continue
            cdata = c.get("data", {})
            body = cdata.get("body", "")
            if not body or len(body) < 15:
                continue

            ext_id = f"reddit_{cdata.get('id', '')}"
            existing = db.query(RawComment).filter(RawComment.external_id == ext_id).first()
            if not existing:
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

            # Recurse into replies
            replies = cdata.get("replies")
            if isinstance(replies, dict):
                reply_children = replies.get("data", {}).get("children", [])
                count += self._save_comments_recursive(db, source, reply_children, post_title, depth + 1)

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
_consecutive_403s = 0


async def _rate_limit(min_delay: float = 2.0):
    """Simple rate limiter for Reddit JSON API."""
    global _last_request_time, _consecutive_403s
    # Back off more aggressively after repeated 403s
    if _consecutive_403s > 2:
        min_delay = max(min_delay, 5.0)
    now = time.time()
    diff = now - _last_request_time
    if diff < min_delay:
        import asyncio
        await asyncio.sleep(min_delay - diff)
    _last_request_time = time.time()


def _track_response(status_code: int):
    """Track 403 responses to adjust rate limiting."""
    global _consecutive_403s
    if status_code == 403:
        _consecutive_403s += 1
    else:
        _consecutive_403s = 0
