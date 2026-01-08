"""SQLAlchemy ORM models for database persistence."""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class MoodCheckInORM(Base):
    """ORM model for MoodCheckIn data."""

    __tablename__ = "mood_checkins"

    id = Column(String(36), primary_key=True)
    team_id = Column(String(36), nullable=False, index=True)
    team_member_id = Column(String(36), nullable=False, index=True)
    emoji = Column(String(10), nullable=False)
    numeric_value = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Composite index for efficient daily queries
    __table_args__ = (
        Index("idx_team_member_date", "team_member_id", "timestamp"),
        Index("idx_team_date", "team_id", "timestamp"),
    )


class TeamMemberORM(Base):
    """ORM model for TeamMember data."""

    __tablename__ = "team_members"

    id = Column(String(36), primary_key=True)
    team_id = Column(String(36), nullable=False, index=True)
    user_id = Column(String(36), nullable=False)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True, index=True)
    joined_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Composite index for team queries
    __table_args__ = (
        Index("idx_team_active", "team_id", "is_active"),
    )


class AlertORM(Base):
    """ORM model for Alert data."""

    __tablename__ = "alerts"

    id = Column(String(36), primary_key=True)
    team_id = Column(String(36), nullable=False, index=True)
    triggered_at = Column(DateTime, nullable=False)
    current_average = Column(Float, nullable=False)
    below_threshold_count = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="active", index=True)
    cleared_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Composite index for active alerts
    __table_args__ = (
        Index("idx_team_status", "team_id", "status"),
    )
