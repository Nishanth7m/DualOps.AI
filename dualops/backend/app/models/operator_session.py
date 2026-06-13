"""
DUALOPS.AI — Operator Session Model
=====================================
Tracks battle sessions between red and blue team operators.
"""

from sqlalchemy import Column, String, DateTime, Enum, Integer, Boolean, Text
from sqlalchemy.sql import func
import uuid
import enum

from app.db.database import Base


class SessionStatus(str, enum.Enum):
    ACTIVE    = "active"
    COMPLETED = "completed"
    ABORTED   = "aborted"


class OperatorSession(Base):
    __tablename__ = "operator_sessions"

    id              = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    red_operator_id = Column(String(36), nullable=True)
    blue_operator_id= Column(String(36), nullable=True)
    status          = Column(Enum(SessionStatus), default=SessionStatus.ACTIVE)

    # Battle results
    attacks_launched  = Column(Integer, default=0)
    attacks_blocked   = Column(Integer, default=0)
    breaches          = Column(Integer, default=0)
    winner            = Column(String(10), nullable=True)  # "red" or "blue"
    battle_log        = Column(Text, nullable=True)        # JSON string

    started_at   = Column(DateTime(timezone=True), server_default=func.now())
    ended_at     = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Session id={self.id} status={self.status}>"
