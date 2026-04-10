"""Opportunity CRUD and listing endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session, joinedload, subqueryload
from sqlalchemy import desc

from app.database import get_db
from app.models import Opportunity, OpportunityStatus, BusinessModel, RawComment
from app.schemas import OpportunityOut, OpportunityDetail, OpportunityUpdate

router = APIRouter(prefix="/api/opportunities", tags=["opportunities"])


@router.get("", response_model=list[OpportunityOut])
def list_opportunities(
    status: Optional[OpportunityStatus] = None,
    category: Optional[str] = None,
    business_model: Optional[BusinessModel] = None,
    min_score: float = Query(0.0, ge=0.0, le=100.0),
    sort_by: str = Query("total_score", regex="^(total_score|volume|urgency_score|created_at)$"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    q = db.query(Opportunity)
    if status:
        q = q.filter(Opportunity.status == status)
    if category:
        q = q.filter(Opportunity.category.ilike(f"%{category}%"))
    if business_model:
        q = q.filter(Opportunity.recommended_business_model == business_model)
    q = q.filter(Opportunity.total_score >= min_score)

    sort_col = getattr(Opportunity, sort_by, Opportunity.total_score)
    q = q.order_by(desc(sort_col))

    return q.offset(offset).limit(limit).all()


@router.get("/{opportunity_id}", response_model=OpportunityDetail)
def get_opportunity(opportunity_id: int, db: Session = Depends(get_db)):
    opp = (
        db.query(Opportunity)
        .options(subqueryload(Opportunity.comments).joinedload(RawComment.source))
        .filter(Opportunity.id == opportunity_id)
        .first()
    )
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    return opp


@router.patch("/{opportunity_id}", response_model=OpportunityOut)
def update_opportunity(
    opportunity_id: int,
    update: OpportunityUpdate,
    db: Session = Depends(get_db),
):
    opp = db.query(Opportunity).filter(Opportunity.id == opportunity_id).first()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    for key, value in update.model_dump(exclude_none=True).items():
        setattr(opp, key, value)
    db.commit()
    db.refresh(opp)
    return opp


@router.get("/categories/list", response_model=list[str])
def list_categories(db: Session = Depends(get_db)):
    rows = (
        db.query(Opportunity.category)
        .filter(Opportunity.category.isnot(None))
        .distinct()
        .all()
    )
    return [r[0] for r in rows if r[0]]
