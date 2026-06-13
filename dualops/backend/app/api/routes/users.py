"""
DUALOPS.AI — Users Routes
===========================
GET    /api/users/profile        → Get own profile
PUT    /api/users/profile        → Update profile
POST   /api/users/change-password → Change password
GET    /api/users/leaderboard    → Top operators
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.db.database import get_db
from app.models.user import User
from app.core.security import verify_password, hash_password
from app.core.dependencies import get_current_user
from app.schemas.schemas import OperatorPublic, OperatorUpdate, PasswordChange, MessageResponse
from typing import List

router = APIRouter()


@router.get("/profile", response_model=OperatorPublic)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get current operator's full profile."""
    return OperatorPublic.model_validate(current_user)


@router.put("/profile", response_model=OperatorPublic)
async def update_profile(
    payload: OperatorUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update operator callsign or team role."""
    if payload.callsign:
        # Check uniqueness
        result = await db.execute(
            select(User).where(User.callsign == payload.callsign, User.id != current_user.id)
        )
        if result.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="Callsign already taken")
        current_user.callsign = payload.callsign

    if payload.team_role:
        current_user.team_role = payload.team_role

    await db.commit()
    await db.refresh(current_user)
    return OperatorPublic.model_validate(current_user)


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    payload: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change operator password."""
    if not current_user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OAuth users do not have a password configured. Password modification disabled."
        )

    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    current_user.hashed_password = hash_password(payload.new_password)
    await db.commit()
    return MessageResponse(message="Password updated successfully")


@router.get("/leaderboard", response_model=List[OperatorPublic])
async def get_leaderboard(
    db: AsyncSession = Depends(get_db),
    limit: int = 10,
):
    """Get top operators by win rate."""
    result = await db.execute(
        select(User)
        .order_by(desc(User.win_rate), desc(User.missions_run))
        .limit(limit)
    )
    operators = result.scalars().all()
    return [OperatorPublic.model_validate(op) for op in operators]
