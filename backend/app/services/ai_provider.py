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
    """Returns realistic mock data for development without API keys."""

    async def analyze_comments(self, comments: list[dict]) -> list[dict]:
        if not comments:
            return []
        comment_ids = [c["external_id"] for c in comments[:3]]
        return [
            {
                "title": "AI-Powered Invoice Reconciliation Tool",
                "problem_statement": "Small business owners spend hours manually matching invoices to payments across multiple platforms",
                "sentiment_score": -0.6,
                "urgency_score": 0.8,
                "confidence_score": 0.75,
                "willingness_to_pay": "$30-80/month",
                "competitors": ["QuickBooks", "Xero", "FreshBooks"],
                "competitor_weaknesses": "Too complex for small teams, expensive, poor multi-platform integration",
                "recommended_business_model": "saas",
                "target_audience": "Small business owners and freelancers",
                "category": "FinTech / Accounting",
                "matching_comment_ids": comment_ids,
            },
            {
                "title": "Neighborhood Skill Exchange Platform",
                "problem_statement": "People want to trade skills (plumbing for web design, tutoring for gardening) locally but have no structured way to do it",
                "sentiment_score": 0.7,
                "urgency_score": 0.5,
                "confidence_score": 0.6,
                "willingness_to_pay": "Free / freemium with premium features",
                "competitors": ["Nextdoor", "TaskRabbit"],
                "competitor_weaknesses": "TaskRabbit is cash-only, Nextdoor lacks structure for barter",
                "recommended_business_model": "marketplace",
                "target_audience": "Local communities, neighborhoods",
                "category": "Community / Marketplace",
                "matching_comment_ids": comment_ids[:1],
            },
        ]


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
