"""Analysis pipeline: takes raw comments → AI → scored opportunities."""

import json
import logging
import time

from sqlalchemy.orm import Session

from app.models import RawComment, Opportunity, BusinessModel, opportunity_comments
from app.services.ai_provider import get_ai_provider

logger = logging.getLogger(__name__)

# Weights for composite score
W_VOLUME = 0.25
W_SENTIMENT = 0.15
W_URGENCY = 0.30
W_CONFIDENCE = 0.20
W_WTP = 0.10  # willingness-to-pay signal


def compute_total_score(
    volume: int,
    sentiment: float,
    urgency: float,
    confidence: float,
    has_wtp: bool,
) -> float:
    """Compute a 0-100 composite opportunity score."""
    # Normalize volume (log scale, cap at ~1000 mentions)
    import math
    vol_norm = min(math.log(max(volume, 1) + 1) / math.log(1001), 1.0)

    # Sentiment: remap from [-1, 1] to [0, 1] — negative sentiment = stronger signal
    sent_norm = (1.0 - sentiment) / 2.0

    wtp_signal = 1.0 if has_wtp else 0.0

    score = (
        W_VOLUME * vol_norm
        + W_SENTIMENT * sent_norm
        + W_URGENCY * urgency
        + W_CONFIDENCE * confidence
        + W_WTP * wtp_signal
    ) * 100

    return round(min(score, 100.0), 1)


async def analyze_unprocessed_comments(db: Session, max_comments: int = 50) -> dict:
    """Main analysis pipeline."""
    start = time.time()

    # Fetch unanalyzed comments
    comments = (
        db.query(RawComment)
        .filter(RawComment.analyzed == False)
        .order_by(RawComment.upvotes.desc())
        .limit(max_comments)
        .all()
    )

    if not comments:
        return {
            "comments_analyzed": 0,
            "opportunities_found": 0,
            "opportunities_updated": 0,
            "duration_seconds": 0.0,
        }

    # Prepare comment data for AI
    comment_dicts = [
        {
            "external_id": c.external_id,
            "content": c.content,
            "upvotes": c.upvotes,
            "parent_title": c.parent_title,
            "source_id": c.source_id,
        }
        for c in comments
    ]

    # Run AI analysis
    provider = get_ai_provider()
    try:
        raw_opportunities = await provider.analyze_comments(comment_dicts)
    except Exception as e:
        logger.error(f"AI analysis failed: {e}")
        return {
            "comments_analyzed": 0,
            "opportunities_found": 0,
            "opportunities_updated": 0,
            "duration_seconds": round(time.time() - start, 2),
        }

    # Create a lookup for comments by external_id
    comment_lookup = {c.external_id: c for c in comments}

    opportunities_found = 0
    opportunities_updated = 0

    for opp_data in raw_opportunities:
        matching_ids = opp_data.get("matching_comment_ids", [])
        matching_comments = [comment_lookup[eid] for eid in matching_ids if eid in comment_lookup]
        volume = max(len(matching_comments), 1)

        # Check for existing similar opportunity (by title similarity)
        existing = (
            db.query(Opportunity)
            .filter(Opportunity.title == opp_data.get("title", ""))
            .first()
        )

        has_wtp = bool(opp_data.get("willingness_to_pay") and opp_data["willingness_to_pay"] != "unclear")

        competitors = opp_data.get("competitors", [])
        if isinstance(competitors, list):
            competitors = json.dumps(competitors)

        bm = opp_data.get("recommended_business_model", "unknown")
        try:
            business_model = BusinessModel(bm)
        except ValueError:
            business_model = BusinessModel.unknown

        total_score = compute_total_score(
            volume=volume,
            sentiment=opp_data.get("sentiment_score", 0),
            urgency=opp_data.get("urgency_score", 0),
            confidence=opp_data.get("confidence_score", 0),
            has_wtp=has_wtp,
        )

        if existing:
            # Update existing opportunity with new data
            existing.volume += volume
            existing.sentiment_score = (existing.sentiment_score + opp_data.get("sentiment_score", 0)) / 2
            existing.urgency_score = max(existing.urgency_score, opp_data.get("urgency_score", 0))
            existing.total_score = compute_total_score(
                volume=existing.volume,
                sentiment=existing.sentiment_score,
                urgency=existing.urgency_score,
                confidence=existing.confidence_score,
                has_wtp=has_wtp,
            )
            for mc in matching_comments:
                if mc not in existing.comments:
                    existing.comments.append(mc)
            opportunities_updated += 1
        else:
            opp = Opportunity(
                title=opp_data.get("title", "Untitled Opportunity"),
                problem_statement=opp_data.get("problem_statement", ""),
                volume=volume,
                sentiment_score=opp_data.get("sentiment_score", 0),
                urgency_score=opp_data.get("urgency_score", 0),
                confidence_score=opp_data.get("confidence_score", 0),
                willingness_to_pay=opp_data.get("willingness_to_pay"),
                competitors=competitors,
                competitor_weaknesses=opp_data.get("competitor_weaknesses"),
                recommended_business_model=business_model,
                target_audience=opp_data.get("target_audience"),
                category=opp_data.get("category"),
                total_score=total_score,
                comments=matching_comments,
            )
            db.add(opp)
            opportunities_found += 1

    # Mark comments as analyzed
    for c in comments:
        c.analyzed = True

    db.commit()
    duration = round(time.time() - start, 2)

    logger.info(
        f"Analysis complete: {len(comments)} comments → "
        f"{opportunities_found} new, {opportunities_updated} updated "
        f"({duration}s)"
    )

    return {
        "comments_analyzed": len(comments),
        "opportunities_found": opportunities_found,
        "opportunities_updated": opportunities_updated,
        "duration_seconds": duration,
    }
