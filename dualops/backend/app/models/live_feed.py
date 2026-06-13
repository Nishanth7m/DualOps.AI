"""
DUALOPS.AI — Live Feed Model
==============================
Stores real-time battle events between AI agents.
"""

from sqlalchemy import Column, String, DateTime, Enum, Text, ForeignKey
from sqlalchemy.sql import func
import uuid
import enum

from app.db.database import Base


class EventType(str, enum.Enum):
    EXPLOIT  = "EXPLOIT"
    BLOCKED  = "BLOCKED"
    RECON    = "RECON"
    BREACH   = "BREACH"
    PATCH    = "PATCH"
    ATTACK   = "ATTACK"
    ALERT    = "ALERT"
    CONTAIN  = "CONTAIN"


class EventSide(str, enum.Enum):
    RED  = "red"
    BLUE = "blue"


class LiveFeedEvent(Base):
    __tablename__ = "live_feed_events"

    id          = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type  = Column(Enum(EventType), nullable=False)
    side        = Column(Enum(EventSide), nullable=False)
    message     = Column(Text, nullable=False)
    operator_id = Column(String(36), ForeignKey("users.id"), nullable=True)
    session_id  = Column(String(36), nullable=True)
    created_at  = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    def __repr__(self):
        return f"<FeedEvent type={self.event_type} side={self.side}>"
