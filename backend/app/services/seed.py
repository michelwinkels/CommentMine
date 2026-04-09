"""Seed data for demo purposes."""

import datetime
import json
from sqlalchemy.orm import Session

from app.models import Source, RawComment, Opportunity, BusinessModel, OpportunityStatus, SourceType


DEMO_SOURCES = [
    {"name": "r/SomebodyMakeThis", "source_type": SourceType.reddit, "url": "https://reddit.com/r/SomebodyMakeThis"},
    {"name": "r/AppIdeas", "source_type": SourceType.reddit, "url": "https://reddit.com/r/AppIdeas"},
    {"name": "r/SaaS", "source_type": SourceType.reddit, "url": "https://reddit.com/r/SaaS"},
    {"name": "r/startups", "source_type": SourceType.reddit, "url": "https://reddit.com/r/startups"},
    {"name": "r/Entrepreneur", "source_type": SourceType.reddit, "url": "https://reddit.com/r/Entrepreneur"},
]

DEMO_COMMENTS = [
    {
        "external_id": "reddit_demo_001",
        "content": "I wish there was an app that would automatically reconcile my invoices across Stripe, PayPal, and my bank account. I've tried QuickBooks and Xero but they're way too complex for a solo founder. I'd gladly pay $50/month for something simple that just works.",
        "author": "frustrated_founder",
        "upvotes": 847,
        "parent_title": "What tool do you wish existed for your business?",
        "source_idx": 0,
    },
    {
        "external_id": "reddit_demo_002",
        "content": "Why isn't there a good neighborhood skill exchange platform? Like I can do web development, my neighbor can fix plumbing. TaskRabbit is pure cash transactions, Nextdoor is just people complaining. Someone should make a proper barter/skill exchange app for local communities.",
        "author": "local_trader",
        "upvotes": 523,
        "parent_title": "App ideas that would actually help communities",
        "source_idx": 1,
    },
    {
        "external_id": "reddit_demo_003",
        "content": "I've tried 5 different pet health tracking apps and they all suck. None of them can talk to my vet's system, none of them have good AI for symptom checking, and the food tracking is always wrong. If someone built a proper pet health platform with vet integration I'd pay $20/month per pet easily.",
        "author": "pet_parent_99",
        "upvotes": 1203,
        "parent_title": "What app would you pay for that doesn't exist yet?",
        "source_idx": 2,
    },
    {
        "external_id": "reddit_demo_004",
        "content": "Somebody make this: a tool that monitors all my SaaS subscriptions and automatically finds me cheaper alternatives or negotiates prices. Between my team's 40+ subscriptions we're hemorrhaging money. I know there's stuff like Cledara but it doesn't do the negotiation/alternative finding part.",
        "author": "saas_overload",
        "upvotes": 1567,
        "parent_title": "SMB SaaS management is broken",
        "source_idx": 0,
    },
    {
        "external_id": "reddit_demo_005",
        "content": "Is there a tool that tracks pricing changes of my competitors automatically? I sell on Amazon and I'm constantly checking 50+ competitor listings manually. Would pay $100/month for automatic price monitoring with alerts and suggestions.",
        "author": "fba_hustler",
        "upvotes": 389,
        "parent_title": "Amazon seller tools wishlist",
        "source_idx": 3,
    },
    {
        "external_id": "reddit_demo_006",
        "content": "Looking for a tool that helps remote teams do async standups with AI summaries. Slack gets noisy, Loom doesn't organize well. Frustrated with all existing solutions. Someone build a proper async standup tool with AI that actually understands context and priorities.",
        "author": "remote_pm",
        "upvotes": 672,
        "parent_title": "Remote work tools that are still missing in 2026",
        "source_idx": 4,
    },
    {
        "external_id": "reddit_demo_007",
        "content": "Can't find a good AI-powered meal planning app that actually accounts for local grocery store prices and availability. All the current ones suggest expensive organic stuff from Whole Foods. I need something that plans healthy meals based on what's on sale at MY local stores. Would pay $15-25/month.",
        "author": "budget_foodie",
        "upvotes": 934,
        "parent_title": "Why are all meal planning apps terrible?",
        "source_idx": 1,
    },
    {
        "external_id": "reddit_demo_008",
        "content": "There should be a platform that connects small business owners with retired executives for mentorship. SCORE exists but it's so bureaucratic and hard to navigate. Imagine a modern, Tinder-like matching system for business mentorship. I'd pay $200/month as a mentee.",
        "author": "biz_mentee",
        "upvotes": 445,
        "parent_title": "Ideas for connecting experienced and new entrepreneurs",
        "source_idx": 4,
    },
    {
        "external_id": "reddit_demo_009",
        "content": "Why doesn't anyone build a proper AI meeting summarizer that integrates with ALL video platforms? I use Zoom, Teams, AND Google Meet depending on the client. Otter.ai is decent but only works well with Zoom. Take my money if you solve this across all platforms.",
        "author": "meeting_overload",
        "upvotes": 2103,
        "parent_title": "Tools we still desperately need in 2026",
        "source_idx": 2,
    },
    {
        "external_id": "reddit_demo_010",
        "content": "I hate that there's no good tool for managing freelance contracts. DocuSign is overkill, Google Docs is unprofessional. Someone please make a simple, beautiful contract builder for freelancers with templates, e-signatures, and payment milestone tracking. $30/month easy.",
        "author": "freelance_dev",
        "upvotes": 756,
        "parent_title": "The freelance toolkit gap",
        "source_idx": 3,
    },
    {
        "external_id": "reddit_demo_011",
        "content": "Frustrated with inventory management. QuickBooks inventory is garbage, Cin7 is $300/month. Need something between free and enterprise for a small e-commerce shop doing $50K-200K/year. Just simple stock tracking with multi-channel sync. Would pay $49-79/month.",
        "author": "smb_seller",
        "upvotes": 612,
        "parent_title": "E-commerce tools that are missing for small sellers",
        "source_idx": 2,
    },
    {
        "external_id": "reddit_demo_012",
        "content": "Somebody make this: an AI that reads apartment/house listings and tells you the REAL condition based on the photos. Every listing says 'recently renovated' but the photos tell a different story. Would be amazing for house hunting. I'd use this religiously.",
        "author": "house_hunter",
        "upvotes": 1845,
        "parent_title": "Real estate tech that should exist",
        "source_idx": 0,
    },
]

DEMO_OPPORTUNITIES = [
    {
        "title": "AI Invoice Reconciliation for Solopreneurs",
        "problem_statement": "Solo founders and small businesses need a simple tool to auto-reconcile invoices across Stripe, PayPal, and bank accounts — existing solutions like QuickBooks and Xero are overly complex.",
        "volume": 847,
        "sentiment_score": -0.6,
        "urgency_score": 0.85,
        "confidence_score": 0.82,
        "willingness_to_pay": "$30-50/month",
        "competitors": json.dumps(["QuickBooks", "Xero", "FreshBooks", "Wave"]),
        "competitor_weaknesses": "Too complex for solo users, expensive per-seat pricing, poor multi-payment-platform integration",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Solo founders, freelancers, small business owners",
        "category": "FinTech / Accounting",
        "total_score": 87.3,
        "comment_ids": ["reddit_demo_001"],
    },
    {
        "title": "Cross-Platform AI Meeting Summarizer",
        "problem_statement": "Professionals using multiple video platforms (Zoom, Teams, Meet) need a single AI summarizer that works across all of them — current tools only support one platform well.",
        "volume": 2103,
        "sentiment_score": -0.4,
        "urgency_score": 0.9,
        "confidence_score": 0.88,
        "willingness_to_pay": "$20-40/month",
        "competitors": json.dumps(["Otter.ai", "Fireflies.ai", "Grain", "tl;dv"]),
        "competitor_weaknesses": "Platform-specific, poor cross-platform support, inaccurate summaries for technical meetings",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Remote professionals, consultants, agencies working with multiple clients",
        "category": "Productivity / AI",
        "total_score": 84.1,
        "comment_ids": ["reddit_demo_009"],
    },
    {
        "title": "AI Real Estate Listing Analyzer",
        "problem_statement": "Home buyers want AI that analyzes listing photos to reveal the true condition of properties, beyond misleading descriptions like 'recently renovated'.",
        "volume": 1845,
        "sentiment_score": -0.3,
        "urgency_score": 0.7,
        "confidence_score": 0.75,
        "willingness_to_pay": "Freemium / $10-20/month",
        "competitors": json.dumps(["Zillow", "Redfin", "Realtor.com"]),
        "competitor_weaknesses": "No AI photo analysis, rely on agent descriptions, no independent quality assessment",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Home buyers, real estate investors, renters",
        "category": "Real Estate / AI",
        "total_score": 78.5,
        "comment_ids": ["reddit_demo_012"],
    },
    {
        "title": "SaaS Subscription Optimizer for SMBs",
        "problem_statement": "Small businesses with 20-50+ SaaS subscriptions need a tool that monitors spending, finds cheaper alternatives, and auto-negotiates pricing.",
        "volume": 1567,
        "sentiment_score": -0.7,
        "urgency_score": 0.8,
        "confidence_score": 0.79,
        "willingness_to_pay": "$99-149/month",
        "competitors": json.dumps(["Cledara", "Zylo", "Productiv", "Vendr"]),
        "competitor_weaknesses": "Don't find alternatives, no auto-negotiation, enterprise-focused pricing",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "SMB operations managers, startup CTOs, finance leads",
        "category": "SaaS Management",
        "total_score": 82.7,
        "comment_ids": ["reddit_demo_004"],
    },
    {
        "title": "Smart Pet Health Platform with Vet Integration",
        "problem_statement": "Pet owners want a comprehensive health tracking app with AI symptom checking, vet system integration, and accurate food/nutrition tracking.",
        "volume": 1203,
        "sentiment_score": -0.5,
        "urgency_score": 0.75,
        "confidence_score": 0.72,
        "willingness_to_pay": "$15-25/month per pet",
        "competitors": json.dumps(["PetDesk", "Pawprint", "Pet First Aid"]),
        "competitor_weaknesses": "No vet system integration, poor AI symptom checking, inaccurate food databases",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Pet owners, multi-pet households",
        "category": "Health & Wellness / Pets",
        "total_score": 74.2,
        "comment_ids": ["reddit_demo_003"],
    },
    {
        "title": "Budget-Aware AI Meal Planner",
        "problem_statement": "People want meal planning that accounts for local grocery store prices and sales — not generic recipes assuming premium ingredients.",
        "volume": 934,
        "sentiment_score": -0.4,
        "urgency_score": 0.65,
        "confidence_score": 0.7,
        "willingness_to_pay": "$15-25/month",
        "competitors": json.dumps(["Mealime", "Eat This Much", "PlateJoy"]),
        "competitor_weaknesses": "No local price integration, assume expensive ingredients, no sale tracking",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Budget-conscious families, health-conscious shoppers",
        "category": "Food & Nutrition",
        "total_score": 71.8,
        "comment_ids": ["reddit_demo_007"],
    },
    {
        "title": "Freelancer Contract & Payment Platform",
        "problem_statement": "Freelancers need a simple, professional contract builder with templates, e-signatures, and payment milestone tracking — existing tools are either overkill or unprofessional.",
        "volume": 756,
        "sentiment_score": -0.5,
        "urgency_score": 0.7,
        "confidence_score": 0.68,
        "willingness_to_pay": "$25-35/month",
        "competitors": json.dumps(["DocuSign", "HelloSign", "Bonsai", "HoneyBook"]),
        "competitor_weaknesses": "DocuSign is overkill, Bonsai tries to do everything, no good middle ground",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Freelance developers, designers, consultants",
        "category": "Freelance / Business Tools",
        "total_score": 69.4,
        "comment_ids": ["reddit_demo_010"],
    },
    {
        "title": "Async Standup Tool with AI Context",
        "problem_statement": "Remote teams need async standup software with AI that understands project context and generates meaningful summaries — Slack is noisy and Loom lacks organization.",
        "volume": 672,
        "sentiment_score": -0.3,
        "urgency_score": 0.6,
        "confidence_score": 0.65,
        "willingness_to_pay": "$8-15/user/month",
        "competitors": json.dumps(["Geekbot", "Standuply", "Range", "Friday"]),
        "competitor_weaknesses": "No real AI understanding, just forms in Slack, don't understand project context",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Remote engineering and product teams",
        "category": "Productivity / Remote Work",
        "total_score": 63.2,
        "comment_ids": ["reddit_demo_006"],
    },
    {
        "title": "SMB Inventory Management Middle Ground",
        "problem_statement": "Small e-commerce sellers ($50K-200K/year) need affordable inventory management with multi-channel sync — existing tools are either free/basic or $300+/month enterprise.",
        "volume": 612,
        "sentiment_score": -0.6,
        "urgency_score": 0.7,
        "confidence_score": 0.73,
        "willingness_to_pay": "$49-79/month",
        "competitors": json.dumps(["QuickBooks Commerce", "Cin7", "Ordoro", "inFlow"]),
        "competitor_weaknesses": "QuickBooks inventory is limited, Cin7 is too expensive, gap in the middle market",
        "recommended_business_model": BusinessModel.saas,
        "target_audience": "Small e-commerce sellers, Shopify/Amazon sellers",
        "category": "E-commerce / Inventory",
        "total_score": 67.9,
        "comment_ids": ["reddit_demo_011"],
    },
    {
        "title": "Neighborhood Skill Exchange Platform",
        "problem_statement": "Local communities want a structured platform to exchange skills (web dev for plumbing, tutoring for gardening) — existing platforms are cash-only or unstructured.",
        "volume": 523,
        "sentiment_score": 0.5,
        "urgency_score": 0.45,
        "confidence_score": 0.55,
        "willingness_to_pay": "Freemium",
        "competitors": json.dumps(["TaskRabbit", "Nextdoor", "Timebanking.org"]),
        "competitor_weaknesses": "TaskRabbit is cash-only, Nextdoor lacks barter structure, timebanks are clunky",
        "recommended_business_model": BusinessModel.marketplace,
        "target_audience": "Local communities, neighborhood groups",
        "category": "Community / Marketplace",
        "total_score": 48.6,
        "comment_ids": ["reddit_demo_002"],
    },
]


def seed_demo_data(db: Session) -> dict:
    """Seed the database with demo data. Returns counts."""
    # Check if already seeded
    existing = db.query(Opportunity).count()
    if existing > 0:
        return {"status": "already_seeded", "opportunities": existing}

    # Create sources
    sources = []
    for s_data in DEMO_SOURCES:
        source = Source(**s_data, last_scraped=datetime.datetime.utcnow())
        db.add(source)
        sources.append(source)
    db.flush()

    # Create comments
    comment_map = {}
    for c_data in DEMO_COMMENTS:
        idx = c_data.pop("source_idx")
        comment = RawComment(
            source_id=sources[idx].id,
            url=f"https://reddit.com/r/example/comments/{c_data['external_id']}",
            timestamp=datetime.datetime.utcnow() - datetime.timedelta(days=len(comment_map)),
            analyzed=True,
            **c_data,
        )
        db.add(comment)
        comment_map[comment.external_id] = comment
    db.flush()

    # Create opportunities linked to comments
    for o_data in DEMO_OPPORTUNITIES:
        comment_ids = o_data.pop("comment_ids")
        opp = Opportunity(**o_data, status=OpportunityStatus.new)
        for cid in comment_ids:
            if cid in comment_map:
                opp.comments.append(comment_map[cid])
        db.add(opp)

    db.commit()

    return {
        "status": "seeded",
        "sources": len(sources),
        "comments": len(comment_map),
        "opportunities": len(DEMO_OPPORTUNITIES),
    }
