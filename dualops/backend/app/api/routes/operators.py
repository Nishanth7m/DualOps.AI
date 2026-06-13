"""
DUALOPS.AI — Operators Routes
===============================
GET /api/operators/all    → List all operators
GET /api/operators/{id}   → Get operator by ID
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.db.database import get_db
from app.models.user import User
from app.core.dependencies import get_current_user
from app.schemas.schemas import OperatorPublic

router = APIRouter()


@router.get("/all", response_model=List[OperatorPublic])
async def get_all_operators(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 50,
):
    """Get all registered operators (requires auth)."""
    result = await db.execute(select(User).offset(skip).limit(limit))
    operators = result.scalars().all()
    return [OperatorPublic.model_validate(op) for op in operators]


@router.get("/{operator_id}", response_model=OperatorPublic)
async def get_operator(
    operator_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific operator by ID."""
    result = await db.execute(select(User).where(User.id == operator_id))
    operator = result.scalar_one_or_none()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return OperatorPublic.model_validate(operator)
