"""
DUALOPS.AI — User Model
========================
SQLAlchemy ORM model for operators/users.
"""

from sqlalchemy import Column, String, Boolean, DateTime, Enum, Integer, Text
from sqlalchemy.sql import func
import uuid
import enum

from app.db.database import Base


class TeamRole(str, enum.Enum):
    RED  = "red"    # Attacker AI operator
    BLUE = "blue"   # Defender AI operator
    ADMIN = "admin" # Platform administrator


class UserStatus(str, enum.Enum):
    ACTIVE   = "active"
    INACTIVE = "inactive"
    BANNED   = "banned"


class User(Base):
    __tablename__ = "users"

    # ── PRIMARY KEY ──
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # ── IDENTITY ──
    callsign    = Column(String(50),  unique=True, nullable=False, index=True)
    email       = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=True)

    # ── ROLE ──
    team_role   = Column(Enum(TeamRole), nullable=False, default=TeamRole.BLUE)
    is_admin    = Column(Boolean, default=False)

    # ── STATUS ──
    status      = Column(Enum(UserStatus), default=UserStatus.ACTIVE)
    is_verified = Column(Boolean, default=False)

    # ── STATS ──
    total_attacks   = Column(Integer, default=0)
    total_defenses  = Column(Integer, default=0)
    win_rate        = Column(Integer, default=0)  # percentage
    missions_run    = Column(Integer, default=0)

    # ── SECURITY ──
    login_attempts  = Column(Integer, default=0)
    locked_until    = Column(DateTime(timezone=True), nullable=True)
    last_login      = Column(DateTime(timezone=True), nullable=True)

    # ── TIMESTAMPS ──
    created_at  = Column(DateTime(timezone=True), server_default=func.now())
    updated_at  = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Operator callsign={self.callsign} team={self.team_role}>"
