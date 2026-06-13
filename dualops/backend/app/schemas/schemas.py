"""
DUALOPS.AI — Schemas (Pydantic Models)
========================================
Request/Response validation for all API endpoints.
"""

from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional
from datetime import datetime
from enum import Enum
import re


# ── ENUMS ──
class TeamRole(str, Enum):
    RED   = "red"
    BLUE  = "blue"
    ADMIN = "admin"


# ════════════════════════════════
# AUTH SCHEMAS
# ════════════════════════════════

class RegisterRequest(BaseModel):
    """Payload for POST /api/auth/register"""
    callsign:  str
    email:     EmailStr
    password:  str
    team_role: TeamRole

    @field_validator("callsign")
    @classmethod
    def validate_callsign(cls, v):
        v = v.strip().upper()
        if len(v) < 3 or len(v) > 30:
            raise ValueError("Callsign must be 3–30 characters")
        if not re.match(r'^[A-Z0-9_]+$', v):
            raise ValueError("Callsign can only contain letters, numbers, and underscores")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r'[A-Z]', v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r'[0-9]', v):
            raise ValueError("Password must contain at least one number")
        return v


class LoginRequest(BaseModel):
    """Payload for POST /api/auth/login"""
    email:    EmailStr
    password: str


class TokenResponse(BaseModel):
    """Response after successful login/register"""
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"
    expires_in:    int
    operator: "OperatorPublic"


class RefreshRequest(BaseModel):
    """Payload for POST /api/auth/refresh"""
    refresh_token: str


# ════════════════════════════════
# USER/OPERATOR SCHEMAS
# ════════════════════════════════

class OperatorPublic(BaseModel):
    """Public operator profile (safe to return in API)"""
    id:            str
    callsign:      str
    email:         str
    team_role:     TeamRole
    is_admin:      bool
    is_verified:   bool
    total_attacks: int
    total_defenses:int
    win_rate:      int
    missions_run:  int
    created_at:    datetime

    class Config:
        from_attributes = True


class OperatorUpdate(BaseModel):
    """Payload to update operator profile"""
    callsign:  Optional[str] = None
    team_role: Optional[TeamRole] = None


class PasswordChange(BaseModel):
    """Payload to change password"""
    current_password: str
    new_password:     str

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, v):
        if len(v) < 8:
            raise ValueError("New password must be at least 8 characters")
        return v


# ════════════════════════════════
# FEED SCHEMAS
# ════════════════════════════════

class FeedEventPublic(BaseModel):
    """Public feed event"""
    id:         str
    event_type: str
    side:       str
    message:    str
    created_at: datetime

    class Config:
        from_attributes = True


# ════════════════════════════════
# GENERAL RESPONSE SCHEMAS
# ════════════════════════════════

class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    status:  str = "success"


class ErrorResponse(BaseModel):
    """Error response"""
    detail: str
    status: str = "error"


# Update forward refs
TokenResponse.model_rebuild()
