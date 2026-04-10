import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, Boolean,
    ForeignKey, Table, Enum as SAEnum,
)
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class SourceType(str, enum.Enum):
    reddit = "reddit"
    amazon = "amazon"
    appstore = "appstore"
    youtube = "youtube"
    producthunt = "producthunt"
    hackernews = "hackernews"
    custom = "custom"


class BusinessModel(str, enum.Enum):
    saas = "saas"
    physical_product = "physical_product"
    marketplace = "marketplace"
    affiliate = "affiliate"
    info_product = "info_product"
    service = "service"
    unknown = "unknown"


class OpportunityStatus(str, enum.Enum):
    new = "new"
    validated = "validated"
    dismissed = "dismissed"
    in_progress = "in_progress"
    archived = "archived"


# Many-to-many link between Opportunity and RawComment
opportunity_comments = Table(
    "opportunity_comments",
    Base.metadata,
    Column("opportunity_id", Integer, ForeignKey("opportunities.id"), primary_key=True),
    Column("comment_id", Integer, ForeignKey("raw_comments.id"), primary_key=True),
)


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    source_type = Column(SAEnum(SourceType), nullable=False)
    url = Column(String(512))
    config = Column(Text)  # JSON config (e.g., subreddit names, search queries)
    active = Column(Boolean, default=True)
    last_scraped = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    comments = relationship("RawComment", back_populates="source")


class RawComment(Base):
    __tablename__ = "raw_comments"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("sources.id"), nullable=False)
    external_id = Column(String(255), unique=True, index=True)
    content = Column(Text, nullable=False)
    author = Column(String(255))
    url = Column(String(512))
    upvotes = Column(Integer, default=0)
    parent_title = Column(String(512))  # Post title or product name
    timestamp = Column(DateTime)
    scraped_at = Column(DateTime, default=datetime.datetime.utcnow)
    analyzed = Column(Boolean, default=False)

    source = relationship("Source", back_populates="comments")
    opportunities = relationship(
        "Opportunity", secondary=opportunity_comments, back_populates="comments"
    )

    @property
    def source_name(self) -> str | None:
        return self.source.name if self.source else None


class Opportunity(Base):
    __tablename__ = "opportunities"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    problem_statement = Column(Text, nullable=False)
    volume = Column(Integer, default=1)  # Number of mentions
    sentiment_score = Column(Float, default=0.0)  # -1.0 to 1.0
    urgency_score = Column(Float, default=0.0)  # 0.0 to 1.0
    confidence_score = Column(Float, default=0.0)  # 0.0 to 1.0
    willingness_to_pay = Column(String(255))  # e.g., "$10-50/month"
    competitors = Column(Text)  # JSON array of competitor info
    competitor_weaknesses = Column(Text)  # What people complain about
    recommended_business_model = Column(SAEnum(BusinessModel), default=BusinessModel.unknown)
    target_audience = Column(String(512))
    category = Column(String(255))
    status = Column(SAEnum(OpportunityStatus), default=OpportunityStatus.new)
    total_score = Column(Float, default=0.0)  # Composite score for ranking
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    comments = relationship(
        "RawComment", secondary=opportunity_comments, back_populates="opportunities"
    )
