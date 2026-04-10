"""Unified AI provider abstraction for OpenAI and Anthropic."""

import json
import logging
from abc import ABC, abstractmethod

from app.config import settings

logger = logging.getLogger(__name__)


OPPORTUNITY_EXTRACTION_PROMPT = """You are an expert market analyst AI. Your job is to analyze user comments from public forums, reviews, and social media to identify **unfulfilled product/service needs**.

For each batch of comments, you must:
1. Identify comments that express a NEED, WISH, FRUSTRATION, or WILLINGNESS TO PAY for something that doesn't exist (or existing solutions are inadequate).
2. Group similar needs together.
3. For each identified opportunity, provide a structured analysis.

Return a JSON array of opportunity objects. Each object must have:
{
  "title": "Short descriptive title (max 10 words)",
  "problem_statement": "One clear sentence describing the unmet need",
  "sentiment_score": <float -1.0 to 1.0, where -1 = very negative/frustrated, 1 = very positive/hopeful>,
  "urgency_score": <float 0.0 to 1.0, how urgently people want this>,
  "confidence_score": <float 0.0 to 1.0, how confident you are this is a real opportunity>,
  "willingness_to_pay": "What people say they'd pay (or 'unclear')",
  "competitors": ["List of existing products/services mentioned"],
  "competitor_weaknesses": "What people complain about in existing solutions",
  "recommended_business_model": "saas | physical_product | marketplace | affiliate | info_product | service",
  "target_audience": "Who would buy this",
  "category": "Product category (e.g., 'Developer Tools', 'Health & Fitness', 'Productivity')",
  "matching_comment_ids": ["external_ids of comments that support this opportunity"]
}

IMPORTANT:
- Only identify REAL opportunities, not trivial complaints
- Be specific about the problem — vague outputs are useless
- If no opportunities are found, return an empty array []
- Return ONLY valid JSON, no markdown or extra text"""


class AIProvider(ABC):
    @abstractmethod
    async def analyze_comments(self, comments: list[dict]) -> list[dict]:
        """Analyze comments and return structured opportunities."""
        pass

    def _build_user_message(self, comments: list[dict]) -> str:
        formatted = []
        for c in comments:
            formatted.append(
                f"[ID: {c['external_id']}] [Source: {c.get('parent_title', 'unknown')}] "
                f"[Upvotes: {c.get('upvotes', 0)}]\n{c['content']}\n"
            )
        return "Analyze these comments for business opportunities:\n\n" + "\n---\n".join(formatted)


class OpenAIProvider(AIProvider):
    def __init__(self):
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)

    async def analyze_comments(self, comments: list[dict]) -> list[dict]:
        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": OPPORTUNITY_EXTRACTION_PROMPT},
                {"role": "user", "content": self._build_user_message(comments)},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        content = response.choices[0].message.content
        parsed = json.loads(content)
        # Handle both {"opportunities": [...]} and direct [...]
        if isinstance(parsed, dict):
            return parsed.get("opportunities", parsed.get("results", []))
        return parsed


class AnthropicProvider(AIProvider):
    def __init__(self):
        from anthropic import AsyncAnthropic
        self.client = AsyncAnthropic(api_key=settings.anthropic_api_key)

    async def analyze_comments(self, comments: list[dict]) -> list[dict]:
        response = await self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            system=OPPORTUNITY_EXTRACTION_PROMPT,
            messages=[
                {"role": "user", "content": self._build_user_message(comments)},
            ],
            temperature=0.3,
        )
        content = response.content[0].text
        # Strip any markdown fencing
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0]
        parsed = json.loads(content)
        if isinstance(parsed, dict):
            return parsed.get("opportunities", parsed.get("results", []))
        return parsed


class MockProvider(AIProvider):
    """Smart heuristic analyzer — no API key needed.
    Groups comments by topic, scores based on signal strength,
    and generates opportunities from real comment content."""

    # Topic patterns: (category, title_template, keywords)
    TOPIC_PATTERNS = [
        ("Developer Tools", "Better Developer {topic} Tool", [
            "api", "developer", "code", "debug", "deploy", "ci/cd", "devops",
            "github", "git", "ide", "testing", "sdk", "cli", "documentation",
        ]),
        ("Productivity / AI", "AI-Powered {topic} Solution", [
            "ai", "automate", "automation", "workflow", "productivity",
            "meeting", "summary", "schedule", "calendar", "email", "note",
        ]),
        ("FinTech / Accounting", "Smart {topic} Platform", [
            "invoice", "payment", "accounting", "finance", "bank", "tax",
            "expense", "billing", "pricing", "revenue", "stripe", "paypal",
        ]),
        ("Marketing / Growth", "{topic} Marketing Tool", [
            "marketing", "seo", "social media", "content", "ads",
            "analytics", "growth", "conversion", "landing page", "email marketing",
        ]),
        ("SaaS Management", "SaaS {topic} Manager", [
            "saas", "subscription", "churn", "onboarding", "pricing",
            "retention", "mrr", "metrics", "dashboard", "b2b",
        ]),
        ("E-commerce", "E-commerce {topic} Solution", [
            "ecommerce", "e-commerce", "shopify", "store", "inventory",
            "shipping", "product", "customer", "order", "fulfillment",
        ]),
        ("Health & Wellness", "Smart {topic} Health App", [
            "health", "fitness", "diet", "nutrition", "mental health",
            "wellness", "sleep", "exercise", "medical", "therapy",
            "pet", "vet", "veterinary", "dog", "cat", "animal",
        ]),
        ("Community / Marketplace", "{topic} Community Platform", [
            "community", "marketplace", "platform", "connect", "local",
            "freelance", "network", "hire", "talent", "gig",
        ]),
        ("Education / Learning", "{topic} Learning Platform", [
            "learn", "course", "education", "tutorial", "training",
            "skill", "teach", "student", "online learning", "bootcamp",
        ]),
        ("Real Estate / PropTech", "Smart {topic} for Real Estate", [
            "real estate", "rental", "property", "tenant", "landlord",
            "housing", "apartment", "mortgage", "listing",
        ]),
    ]

    # Business model detection keywords
    BM_SIGNALS = {
        "saas": ["monthly", "subscription", "per month", "/mo", "saas", "software", "app", "tool", "platform"],
        "marketplace": ["marketplace", "connect", "match", "two-sided", "buyers", "sellers", "hire"],
        "service": ["service", "agency", "consulting", "done for you", "managed"],
        "info_product": ["course", "ebook", "guide", "template", "tutorial", "training"],
    }

    WTP_PATTERNS = [
        ("would pay", True), ("i'd pay", True), ("willing to pay", True),
        ("shut up and take my money", True), ("gladly pay", True),
        ("$", True), ("per month", True), ("/mo", True),
    ]

    URGENCY_KEYWORDS = [
        "frustrated", "hate", "annoyed", "tired of", "sick of", "fed up",
        "drives me crazy", "worst part", "pain point", "desperately",
        "need this now", "urgent", "critical", "blocking", "can't work",
    ]

    async def analyze_comments(self, comments: list[dict]) -> list[dict]:
        if not comments:
            return []

        # Step 1: Classify each comment into topic categories
        classified: dict[str, list[dict]] = {}
        for comment in comments:
            text = f"{comment.get('parent_title', '')} {comment['content']}".lower()
            best_cat = None
            best_score = 0
            for cat, _title_tmpl, keywords in self.TOPIC_PATTERNS:
                score = sum(1 for kw in keywords if kw in text)
                if score > best_score:
                    best_score = score
                    best_cat = cat
            if best_cat is None or best_score < 1:
                best_cat = "General / Other"
            classified.setdefault(best_cat, []).append(comment)

        # Step 2: For each category group, build an opportunity
        opportunities = []
        for category, group in classified.items():
            if len(group) == 0:
                continue

            # Find the most upvoted comment as representative
            group.sort(key=lambda c: c.get("upvotes", 0), reverse=True)
            top_comment = group[0]

            # Build a concise title from the category and top content
            title = self._generate_title(category, group)

            # Build problem statement — find the best signal comment across ALL comments
            import re

            # Signal phrases to find in problem statement candidates
            signal_phrases = [
                "wish there", "i wish", "need a", "need an", "need something",
                "frustrated", "can't find", "doesn't exist", "nothing works",
                "looking for a", "looking for an", "tired of",
                "why isn't", "why doesn't", "why can't",
                "should be", "should have", "would pay", "i'd pay",
                "somebody make", "someone should", "there should be",
                "no good", "no alternative", "suck", "terrible", "garbage",
                "too expensive", "overpriced", "missing",
                "app that", "tool that", "platform that",
                "manage", "automate", "track", "monitor",
            ]

            # First try: find a comment with strong signal phrases
            best_problem_comment = None
            for c in group:
                content_lower = c["content"].lower()
                if any(sp in content_lower for sp in signal_phrases):
                    best_problem_comment = c
                    break

            # Second try: find a post (selftext) which usually describes the idea
            if not best_problem_comment:
                for c in group:
                    if c["content"].startswith("[Post] ") and len(c["content"]) > 50:
                        best_problem_comment = c
                        break

            # Last resort: use the highest upvoted comment
            if not best_problem_comment:
                best_problem_comment = top_comment

            problem = best_problem_comment["content"][:300].strip()
            if problem.startswith("[Post] "):
                problem = problem[7:]
            problem = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', problem)
            problem = re.sub(r'https?://\S+', '', problem)
            problem = problem.strip()
            if len(problem) > 200:
                cut = problem[:200].rfind('.')
                if cut > 100:
                    problem = problem[:cut + 1]
                else:
                    problem = problem[:197] + "..."

            # Detect business model
            all_text = " ".join(c["content"].lower() for c in group)
            bm = "unknown"
            bm_best = 0
            for model, signals in self.BM_SIGNALS.items():
                score = sum(1 for s in signals if s in all_text)
                if score > bm_best:
                    bm_best = score
                    bm = model

            # Detect WTP
            wtp = "unclear"
            for pattern, _ in self.WTP_PATTERNS:
                if pattern in all_text:
                    wtp = "Users expressed willingness to pay"
                    # Try to find dollar amounts
                    import re
                    dollar_match = re.search(r'\$\d+[\-–]?\$?\d*(?:/mo(?:nth)?)?', all_text)
                    if dollar_match:
                        wtp = dollar_match.group(0)
                    break

            # Compute scores
            volume = len(group)
            total_upvotes = sum(c.get("upvotes", 0) for c in group)

            # Urgency based on frustration keywords
            urgency_hits = sum(1 for kw in self.URGENCY_KEYWORDS if kw in all_text)
            urgency = min(0.3 + urgency_hits * 0.1, 1.0)

            # Sentiment: more negative keywords = more negative
            sentiment = -0.1 * min(urgency_hits, 5) + 0.1 * (1 if wtp != "unclear" else 0)
            sentiment = max(-1.0, min(1.0, sentiment))

            # Confidence based on volume and upvote support
            confidence = min(0.3 + volume * 0.08 + (total_upvotes / max(volume, 1)) * 0.02, 0.95)

            # Extract competitors mentioned
            competitor_brands = [
                "slack", "notion", "airtable", "trello", "asana", "jira",
                "quickbooks", "xero", "freshbooks", "stripe", "shopify",
                "zapier", "mailchimp", "hubspot", "salesforce", "zoom",
                "figma", "canva", "calendly", "typeform", "intercom",
                "monday.com", "clickup", "todoist", "linear", "vercel",
                "netlify", "heroku", "aws", "firebase", "supabase",
            ]
            found_competitors = list(set(
                brand.title() for brand in competitor_brands if brand in all_text
            ))

            # Target audience from subreddit context
            audience_map = {
                "Developer Tools": "Developers and engineering teams",
                "Productivity / AI": "Knowledge workers and remote teams",
                "FinTech / Accounting": "Small business owners and freelancers",
                "Marketing / Growth": "Marketers and growth teams",
                "SaaS Management": "SaaS founders and operators",
                "E-commerce": "E-commerce sellers and store owners",
                "Health & Wellness": "Health-conscious consumers",
                "Community / Marketplace": "Local communities and freelancers",
                "Education / Learning": "Students and lifelong learners",
                "Real Estate / PropTech": "Property owners, buyers, and investors",
            }

            # Skip opportunities with very weak problem statements
            # Use compound phrases to avoid false positives from generic single words
            strong_signals = [
                "wish there", "i wish", "need a", "need an", "need something",
                "frustrated with", "can't find", "doesn't exist", "nothing works",
                "looking for a", "looking for an", "tired of",
                "why isn't there", "why doesn't", "why can't",
                "should be", "should have", "would pay", "i'd pay",
                "somebody make", "someone should build", "there should be",
                "no good", "no alternative", "suck", "terrible", "garbage",
                "too expensive", "overpriced", "missing",
                "app that", "tool that", "platform that", "service that",
                "software that", "solution for", "tool for",
                "manage", "automate", "track", "monitor", "optimize",
                "inventory", "invoice", "subscription",
            ]
            problem_has_signal = any(sw in problem.lower() for sw in strong_signals)
            # Accept if: (1) problem has signal, or (2) many comments in group (real pattern)
            if len(problem) < 30:
                continue
            if not problem_has_signal and len(group) < 10:
                continue

            opportunities.append({
                "title": title,
                "problem_statement": problem,
                "sentiment_score": round(sentiment, 2),
                "urgency_score": round(urgency, 2),
                "confidence_score": round(confidence, 2),
                "willingness_to_pay": wtp,
                "competitors": found_competitors[:5],
                "competitor_weaknesses": f"Users complain about complexity, pricing, and missing features in existing {category.lower()} solutions",
                "recommended_business_model": bm,
                "target_audience": audience_map.get(category, "General consumers and businesses"),
                "category": category,
                "matching_comment_ids": [c["external_id"] for c in group],
            })

        # Sort by a rough score and return top results
        opportunities.sort(key=lambda o: len(o["matching_comment_ids"]) * (o["urgency_score"] + o["confidence_score"]), reverse=True)
        return opportunities[:15]

    def _generate_title(self, category: str, group: list[dict]) -> str:
        """Generate a concise, descriptive opportunity title from actual content."""
        import re

        # Try to extract a meaningful topic from the highest-upvoted post's title
        top_comment = group[0]
        parent_title = top_comment.get("parent_title", "")

        # Clean the title: strip common Reddit prefixes
        title_clean = parent_title
        prefixes_to_strip = [
            r"^\[?\s*(?:Post|OC|Idea|Concept|App Idea|Startup Idea|SaaS Idea|Business Idea)\s*\]?\s*[-:.]?\s*",
            r"^(?:I wish|If only|Why isn't there|Why doesn't|Someone should (?:make|build)|Somebody make this:?\s*|There should be)\s*",
            r"^(?:Looking for|Need a|Is there|Does anyone know|Can anyone recommend)\s*",
            r"^(?:What\s+(?:tool|app|software|service|platform)\s+(?:do\s+you|would\s+you)\s+(?:wish\s+existed|pay\s+for|recommend|use))[^a-zA-Z]*",
            r"^(?:App\s+ideas?|App'?s?)\s+(?:that\s+)?",
        ]
        for pat in prefixes_to_strip:
            title_clean = re.sub(pat, "", title_clean, flags=re.IGNORECASE)

        # Take the first meaningful phrase (up to 50 chars)
        title_clean = title_clean.strip().strip("?!.,:;")
        if len(title_clean) > 50:
            # Cut at a word boundary
            cut = title_clean[:50].rfind(" ")
            if cut > 15:
                title_clean = title_clean[:cut]
            # If there's a sentence break, prefer ending at a complete sentence
            for sep in [". ", "? ", "! ", ", "]:
                last_sep = title_clean.rfind(sep)
                if last_sep > 20:
                    candidate = title_clean[:last_sep].strip()
                    if len(candidate) >= 20:
                        title_clean = candidate
                        break

        # Remove trailing prepositions, articles, conjunctions, numbers, and short fragments
        trailing_words = {"in", "on", "at", "to", "for", "of", "with", "by", "from",
                         "as", "a", "an", "the", "and", "or", "but", "is", "are",
                         "that", "this", "my", "your", "our", "it", "its", "so",
                         "small", "really", "very", "just", "all", "got", "me",
                         "i", "you", "we", "they", "he", "she", "not", "will",
                         "can", "do", "did", "has", "have", "had", "was", "were",
                         "been", "being", "about", "up", "down", "out", "into"}
        words = title_clean.split()
        # Also strip trailing numbers (like "18", "32")
        while words and (words[-1].lower() in trailing_words or len(words[-1]) <= 2 or words[-1].isdigit()):
            words.pop()
        # Also remove leading fragments and prepositions
        leading_strip = {"for", "to", "in", "on", "at", "by", "with", "from", "of",
                        "a", "an", "the", "and", "or", "but", "that", "which",
                        "your", "my", "our", "their", "its", "his", "her"}
        while words and (len(words[0]) <= 2 or words[0].lower() in leading_strip):
            words.pop(0)
        title_clean = " ".join(words)

        if len(title_clean) >= 12:
            # Capitalize words properly
            result_words = []
            for w in title_clean.split()[:7]:
                if w.lower() in {"a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with"}:
                    result_words.append(w.lower())
                else:
                    result_words.append(w.capitalize() if w.islower() else w)
            # Always capitalize first word
            if result_words:
                result_words[0] = result_words[0].capitalize() if result_words[0].islower() else result_words[0]
            return " ".join(result_words)

        # Fallback: use category-based generic titles
        fallbacks = {
            "Developer Tools": "Developer Tooling Platform",
            "Productivity / AI": "AI Productivity Assistant",
            "FinTech / Accounting": "Smart Finance & Accounting Tool",
            "Marketing / Growth": "Marketing Growth Engine",
            "SaaS Management": "SaaS Subscription Optimizer",
            "E-commerce": "E-commerce Operations Manager",
            "Health & Wellness": "Health & Wellness Tracker",
            "Community / Marketplace": "Community Marketplace Platform",
            "Education / Learning": "Interactive Learning Hub",
            "Real Estate / PropTech": "PropTech Property Solution",
            "General / Other": "Multi-Purpose Solution",
        }
        return fallbacks.get(category, f"{category} Tool")


def get_ai_provider() -> AIProvider:
    """Factory to get the configured AI provider."""
    provider = settings.ai_provider.lower()

    if provider == "openai" and settings.openai_api_key:
        logger.info("Using OpenAI provider")
        return OpenAIProvider()
    elif provider == "anthropic" and settings.anthropic_api_key:
        logger.info("Using Anthropic provider")
        return AnthropicProvider()
    else:
        logger.warning("No valid AI API key found — using mock provider")
        return MockProvider()
