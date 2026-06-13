"""
DUALOPS.AI — Battle Routes
============================
POST /api/battle/start        → Start a new AI vs AI battle
GET  /api/battle/{id}/status  → Get live battle status
GET  /api/battle/{id}/result  → Get completed battle result
POST /api/battle/{id}/round   → Run a single round (step mode)
GET  /api/battle/history      → Get past battles
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
import asyncio

from app.db.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.live_feed import LiveFeedEvent, EventType, EventSide
from app.services.battle_engine import battle_engine

router = APIRouter()


# ── REQUEST SCHEMAS ──
class BattleStartRequest(BaseModel):
    red_skill:  int = 60    # 1-100
    blue_skill: int = 55    # 1-100
    max_rounds: int = 10    # 5-20
    mode:       str = "full"  # "full" or "step"


# ════════════════════════════════
# START BATTLE
# ════════════════════════════════
@router.post("/start")
async def start_battle(
    payload: BattleStartRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Start a new Red vs Blue AI battle."""

    # Validate inputs
    payload.red_skill  = max(1, min(100, payload.red_skill))
    payload.blue_skill = max(1, min(100, payload.blue_skill))
    payload.max_rounds = max(5, min(20, payload.max_rounds))

    if payload.mode == "full":
        # Run complete battle immediately
        result = battle_engine.run_full_battle(
            red_skill   = payload.red_skill,
            blue_skill  = payload.blue_skill,
            max_rounds  = payload.max_rounds,
            operator_id = current_user.id,
        )

        # Save key events to live feed
        await _save_battle_events(result, db)

        # Update user stats
        if result.winner == current_user.team_role:
            current_user.win_rate = min(100, current_user.win_rate + 5)
        current_user.missions_run += 1
        if current_user.team_role == "red":
            current_user.total_attacks += result.total_rounds
        else:
            current_user.total_defenses += result.total_rounds
        await db.commit()

        return {
            "status":      "completed",
            "battle_id":   result.battle_id,
            "winner":      result.winner,
            "summary":     result.summary,
            "red_score":   result.red_score,
            "blue_score":  result.blue_score,
            "total_rounds":result.total_rounds,
            "threat_level":result.threat_level,
            "duration_ms": result.duration_ms,
            "red_agent":   result.red_agent,
            "blue_agent":  result.blue_agent,
            "rounds":      result.rounds,
        }

    else:
        # Step mode — create battle, run manually round by round
        battle_id = battle_engine.create_battle(
            red_skill   = payload.red_skill,
            blue_skill  = payload.blue_skill,
            max_rounds  = payload.max_rounds,
            operator_id = current_user.id,
        )
        return {
            "status":    "started",
            "battle_id": battle_id,
            "message":   f"Battle {battle_id} ready. POST /api/battle/{battle_id}/round to advance.",
        }


# ════════════════════════════════
# RUN SINGLE ROUND (Step Mode)
# ════════════════════════════════
@router.post("/{battle_id}/round")
async def run_round(
    battle_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Run a single round of an active battle."""
    result = battle_engine.run_round(battle_id)
    if not result:
        raise HTTPException(status_code=404, detail="Battle not found or already completed")

    status = battle_engine.get_battle_status(battle_id)

    return {
        "round":        result.round_number,
        "red_action":   result.red_action,
        "red_success":  result.red_success,
        "red_damage":   result.red_damage,
        "red_desc":     result.red_description,
        "blue_action":  result.blue_action,
        "blue_success": result.blue_success,
        "blue_defense": result.blue_defense,
        "blue_desc":    result.blue_description,
        "net_damage":   result.net_damage,
        "battle_status":status["status"],
        "red_health":   status["red"]["health"],
        "blue_health":  status["blue"]["health"],
    }


# ════════════════════════════════
# GET BATTLE STATUS
# ════════════════════════════════
@router.get("/{battle_id}/status")
async def get_battle_status(
    battle_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get live status of an active battle."""
    status = battle_engine.get_battle_status(battle_id)
    if not status:
        raise HTTPException(status_code=404, detail="Battle not found")
    return status


# ════════════════════════════════
# QUICK DEMO BATTLE (No Auth)
# ════════════════════════════════
@router.get("/demo")
async def demo_battle():
    """Run a quick demo battle — no auth required. Great for testing!"""
    result = battle_engine.run_full_battle(
        red_skill  = random.randint(50, 80),
        blue_skill = random.randint(45, 75),
        max_rounds = 5,
    )
    return {
        "battle_id":   result.battle_id,
        "winner":      result.winner,
        "summary":     result.summary,
        "red_score":   result.red_score,
        "blue_score":  result.blue_score,
        "total_rounds":result.total_rounds,
        "rounds":      result.rounds,
    }


# ════════════════════════════════
# HELPER: Save events to DB
# ════════════════════════════════
async def _save_battle_events(result, db: AsyncSession):
    """Save battle highlights to the live feed database."""
    try:
        for r in result.rounds[:5]:  # Save first 5 rounds
            if r["red_success"]:
                event = LiveFeedEvent(
                    event_type = EventType.EXPLOIT,
                    side       = EventSide.RED,
                    message    = r["red_description"][:120],
                )
                db.add(event)

            if r["blue_success"]:
                event = LiveFeedEvent(
                    event_type = EventType.BLOCKED,
                    side       = EventSide.BLUE,
                    message    = r["blue_description"][:120],
                )
                db.add(event)

        await db.commit()
    except Exception:
        pass  # Don't fail the battle if feed saving fails


import random
