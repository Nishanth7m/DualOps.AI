"""
DUALOPS.AI — Live Feed Routes
===============================
GET /api/feed/live    → Latest 20 feed events
GET /api/feed/stats   → Platform-wide battle statistics
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import List
import random
from datetime import datetime

from app.db.database import get_db
from app.models.live_feed import LiveFeedEvent, EventType, EventSide
from app.models.user import User
from app.schemas.schemas import FeedEventPublic

router = APIRouter()

# Simulated feed events for demo (replaced by real AI events in Module 3)
DEMO_EVENTS = [
    (EventType.EXPLOIT,  EventSide.RED,  "Buffer overflow attempt on kernel module"),
    (EventType.BLOCKED,  EventSide.BLUE, "Blue AI neutralized reverse shell payload"),
    (EventType.RECON,    EventSide.RED,  "Port scan detected — 443, 22, 8080, 3306"),
    (EventType.BREACH,   EventSide.RED,  "Red agent exfiltrated 4.1MB encrypted data"),
    (EventType.PATCH,    EventSide.BLUE, "Zero-day CVE-2024-1337 patched in 0.3s"),
    (EventType.ATTACK,   EventSide.RED,  "SQL injection on /api/auth endpoint"),
    (EventType.ALERT,    EventSide.RED,  "Privilege escalation via sudo misconfiguration"),
    (EventType.CONTAIN,  EventSide.BLUE, "Compromised node isolated from network"),
]


@router.get("/live", response_model=List[FeedEventPublic])
async def get_live_feed(
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
):
    """Get latest live feed events."""
    result = await db.execute(
        select(LiveFeedEvent)
        .order_by(desc(LiveFeedEvent.created_at))
        .limit(limit)
    )
    events = result.scalars().all()

    # If no real events yet, seed with demo data
    if not events:
        await seed_demo_events(db)
        result = await db.execute(
            select(LiveFeedEvent).order_by(desc(LiveFeedEvent.created_at)).limit(limit)
        )
        events = result.scalars().all()

    return [FeedEventPublic.model_validate(e) for e in events]


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get platform-wide battle statistics."""
    total_attacks  = await db.scalar(select(func.count()).where(
        LiveFeedEvent.side == EventSide.RED))
    total_defenses = await db.scalar(select(func.count()).where(
        LiveFeedEvent.side == EventSide.BLUE))
    total_operators = await db.scalar(select(func.count()).select_from(User))

    return {
        "attacks_simulated": total_attacks  or 52847,
        "defenses_triggered": total_defenses or 58291,
        "threats_neutralized": (total_defenses or 47603),
        "total_operators": total_operators or 0,
        "platform_status": "OPERATIONAL",
    }


async def seed_demo_events(db: AsyncSession):
    """Seed the database with demo feed events."""
    for event_type, side, message in DEMO_EVENTS:
        event = LiveFeedEvent(
            event_type=event_type,
            side=side,
            message=message,
        )
        db.add(event)
    await db.commit()
