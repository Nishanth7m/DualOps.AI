"""
DUALOPS.AI — Auth Routes
==========================
POST /api/auth/register  → Create new operator account
POST /api/auth/login     → Login and get tokens
POST /api/auth/refresh   → Refresh access token
POST /api/auth/logout    → Logout (client clears token)
GET  /api/auth/me        → Get current operator profile
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response, Cookie
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta
from typing import Optional
import secrets
import httpx
import re

from app.db.database import get_db
from app.models.user import User, UserStatus, TeamRole
from app.core.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token
)
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.schemas.schemas import (
    RegisterRequest, LoginRequest, TokenResponse,
    RefreshRequest, OperatorPublic, MessageResponse
)

router = APIRouter()


# ── OAUTH SETUP CHECKS ──
def oauth_configured(client_id: Optional[str]) -> bool:
    """True when a real client ID is set, not a blank or example value."""
    value = (client_id or "").lower()
    return bool(value) and "dummy" not in value and not value.startswith("your")


def use_test_login(client_id: Optional[str], provider: str) -> bool:
    """
    Decide between the simulated login and the real provider.

    The simulated login signs in without a password, so it needs an explicit
    opt-in and never works beside real credentials.
    """
    if oauth_configured(client_id):
        return False
    if settings.OAUTH_TEST_LOGIN:
        return True
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=f"{provider} login is not set up on this server",
    )


def pick_verified_email(emails: list[dict], preferred: Optional[str] = None) -> Optional[str]:
    """
    Choose an email from GitHub's list, using only verified ones.

    Accounts are matched by email, so an unverified address would let someone
    sign in as its real owner.
    """
    verified = [e for e in emails if e.get("verified") is True and e.get("email")]
    for entry in verified:
        if entry["email"] == preferred:
            return preferred
    for entry in verified:
        if entry.get("primary"):
            return entry["email"]
    return verified[0]["email"] if verified else None


# Helper to sanitize and create unique callsign
async def generate_unique_callsign(base_callsign: str, db: AsyncSession) -> str:
    # Remove non-alphanumeric/underscore
    sanitized = re.sub(r'[^A-Za-z0-9_]', '', base_callsign).upper()
    if len(sanitized) < 3:
        sanitized = "OPERATOR_" + sanitized
    if len(sanitized) > 25:
        sanitized = sanitized[:25]
    
    # Check if exists, append random suffix if needed
    callsign = sanitized
    suffix = 1
    while True:
        result = await db.execute(select(User).where(User.callsign == callsign))
        if not result.scalar_one_or_none():
            return callsign
        callsign = f"{sanitized}_{suffix}"
        suffix += 1


# ════════════════════════════════
# REGISTER
# ════════════════════════════════
@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(
    payload: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """Register a new operator."""

    # Check if email already exists
    result = await db.execute(select(User).where(User.email == payload.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Check if callsign already exists
    result = await db.execute(select(User).where(User.callsign == payload.callsign))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Callsign already taken"
        )

    # Create new user
    new_user = User(
        callsign=payload.callsign,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        team_role=TeamRole(payload.team_role.value),
        is_verified=False,
        last_login=datetime.utcnow(),
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # Generate tokens
    access_token  = create_access_token({"sub": new_user.id, "role": new_user.team_role})
    refresh_token = create_refresh_token({"sub": new_user.id})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        operator=OperatorPublic.model_validate(new_user),
    )


# ════════════════════════════════
# LOGIN
# ════════════════════════════════
@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Authenticate an operator."""

    # Find user by email
    result = await db.execute(select(User).where(User.email == payload.email))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Check if account is locked
    if user.locked_until and user.locked_until > datetime.utcnow():
        remaining = (user.locked_until - datetime.utcnow()).seconds // 60
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Account locked. Try again in {remaining} minutes."
        )

    # Verify password
    if not user.hashed_password or not verify_password(payload.password, user.hashed_password):
        # Increment failed attempts
        user.login_attempts += 1
        if user.login_attempts >= settings.MAX_LOGIN_ATTEMPTS:
            user.locked_until = datetime.utcnow() + timedelta(minutes=settings.LOCKOUT_MINUTES)
            user.login_attempts = 0
            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Too many failed attempts. Account locked for {settings.LOCKOUT_MINUTES} minutes."
            )
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Check account status
    if user.status == UserStatus.BANNED:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is banned")

    # Reset login attempts on success
    user.login_attempts = 0
    user.locked_until   = None
    user.last_login     = datetime.utcnow()
    await db.commit()
    await db.refresh(user)

    # Generate tokens
    access_token  = create_access_token({"sub": user.id, "role": user.team_role})
    refresh_token = create_refresh_token({"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        operator=OperatorPublic.model_validate(user),
    )


# ════════════════════════════════
# REFRESH TOKEN
# ════════════════════════════════
@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    payload: RefreshRequest,
    db: AsyncSession = Depends(get_db)
):
    """Issue a new access token using a refresh token."""
    decoded = decode_token(payload.refresh_token)

    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=400, detail="Invalid refresh token")

    user_id = decoded.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=401, detail="Operator not found")

    access_token  = create_access_token({"sub": user.id, "role": user.team_role})
    refresh_token = create_refresh_token({"sub": user.id})

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        operator=OperatorPublic.model_validate(user),
    )


# ════════════════════════════════
# GET CURRENT USER
# ════════════════════════════════
@router.get("/me", response_model=OperatorPublic)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get currently authenticated operator profile."""
    return OperatorPublic.model_validate(current_user)


# ════════════════════════════════
# LOGOUT
# ════════════════════════════════
@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: User = Depends(get_current_user)):
    """Logout — client should discard the token."""
    return MessageResponse(message=f"Operator {current_user.callsign} logged out successfully")


# ════════════════════════════════
# GOOGLE OAUTH
# ════════════════════════════════
@router.get("/google/login")
async def google_login():
    """Redirect to Google OAuth consent screen."""
    # CSRF state parameter
    state = secrets.token_hex(16)

    # Simulated login for local development only
    if use_test_login(settings.GOOGLE_CLIENT_ID, "Google"):
        # Redirect directly to callback with simulated code/state
        redirect_resp = RedirectResponse(url=f"/api/auth/google/callback?code=sim-google-code&state={state}")
    else:
        # Build real Google OAuth URL
        redirect_uri = f"{settings.FRONTEND_URL}/api/auth/google/callback"
        google_url = (
            "https://accounts.google.com/o/oauth2/v2/auth?"
            "response_type=code&"
            f"client_id={settings.GOOGLE_CLIENT_ID}&"
            f"redirect_uri={redirect_uri}&"
            "scope=openid%20profile%20email&"
            f"state={state}"
        )
        redirect_resp = RedirectResponse(url=google_url)

    redirect_resp.set_cookie(
        key="oauth_state",
        value=state,
        httponly=True,
        max_age=600,  # 10 minutes
        samesite="lax"
    )
    return redirect_resp


@router.get("/google/callback")
async def google_callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
    oauth_state: Optional[str] = Cookie(None)
):
    """Callback from Google OAuth."""
    # Verify state to prevent CSRF
    if not oauth_state or oauth_state != state:
        raise HTTPException(status_code=400, detail="Invalid state parameter (CSRF protection failed)")
    
    email = None
    name = None

    if use_test_login(settings.GOOGLE_CLIENT_ID, "Google"):
        if code != "sim-google-code":
            raise HTTPException(status_code=400, detail="Invalid test login code")
        # Simulate OAuth response
        email = "oauth_google_test@dualops.ai"
        name = "GOOGLE_DEV_HERO"
    else:
        # Exchange authorization code for token
        redirect_uri = f"{settings.FRONTEND_URL}/api/auth/google/callback"
        async with httpx.AsyncClient() as client:
            token_res = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "grant_type": "authorization_code",
                }
            )
            if not token_res.is_success:
                raise HTTPException(status_code=400, detail="Google authentication failed")
            
            tokens = token_res.json()
            access_token = tokens.get("access_token")

            # Fetch user info
            userinfo_res = await client.get(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            if not userinfo_res.is_success:
                raise HTTPException(status_code=400, detail="Failed to fetch user info from Google")
            
            userinfo = userinfo_res.json()
            # Accounts are matched by email, so accept only a verified one
            if userinfo.get("email_verified") is not True:
                raise HTTPException(status_code=400, detail="Your Google email address is not verified")
            email = userinfo.get("email")
            name = userinfo.get("name") or userinfo.get("given_name") or "GOOGLE_USER"

    if not email:
        raise HTTPException(status_code=400, detail="No email returned from Google account")

    # Find or create user
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        callsign = await generate_unique_callsign(name, db)
        user = User(
            callsign=callsign,
            email=email,
            hashed_password=None,  # No password for OAuth users
            team_role=TeamRole.BLUE,  # Default role
            is_verified=True,
            last_login=datetime.utcnow(),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        user.last_login = datetime.utcnow()
        await db.commit()

    # Generate JWT
    jwt_access = create_access_token({"sub": user.id, "role": user.team_role})
    jwt_refresh = create_refresh_token({"sub": user.id})

    # Redirect to frontend with tokens
    return RedirectResponse(
        url=f"{settings.FRONTEND_URL}/dualops-login.html?token={jwt_access}&refresh_token={jwt_refresh}"
    )


# ════════════════════════════════
# GITHUB OAUTH
# ════════════════════════════════
@router.get("/github/login")
async def github_login():
    """Redirect to GitHub OAuth consent screen."""
    state = secrets.token_hex(16)

    if use_test_login(settings.GITHUB_CLIENT_ID, "GitHub"):
        redirect_resp = RedirectResponse(url=f"/api/auth/github/callback?code=sim-github-code&state={state}")
    else:
        redirect_uri = f"{settings.FRONTEND_URL}/api/auth/github/callback"
        github_url = (
            "https://github.com/login/oauth/authorize?"
            f"client_id={settings.GITHUB_CLIENT_ID}&"
            f"redirect_uri={redirect_uri}&"
            "scope=read:user%20user:email&"
            f"state={state}"
        )
        redirect_resp = RedirectResponse(url=github_url)

    redirect_resp.set_cookie(
        key="oauth_state",
        value=state,
        httponly=True,
        max_age=600,
        samesite="lax"
    )
    return redirect_resp


@router.get("/github/callback")
async def github_callback(
    code: str,
    state: str,
    db: AsyncSession = Depends(get_db),
    oauth_state: Optional[str] = Cookie(None)
):
    """Callback from GitHub OAuth."""
    # Verify state to prevent CSRF
    if not oauth_state or oauth_state != state:
        raise HTTPException(status_code=400, detail="Invalid state parameter (CSRF protection failed)")
    email = None
    name = None

    if use_test_login(settings.GITHUB_CLIENT_ID, "GitHub"):
        if code != "sim-github-code":
            raise HTTPException(status_code=400, detail="Invalid test login code")
        email = "oauth_github_test@dualops.ai"
        name = "GITHUB_OCTOCAT"
    else:
        # Exchange code
        redirect_uri = f"{settings.FRONTEND_URL}/api/auth/github/callback"
        async with httpx.AsyncClient() as client:
            token_res = await client.post(
                "https://github.com/login/oauth/access_token",
                headers={"Accept": "application/json"},
                data={
                    "client_id": settings.GITHUB_CLIENT_ID,
                    "client_secret": settings.GITHUB_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": redirect_uri,
                }
            )
            if not token_res.is_success:
                raise HTTPException(status_code=400, detail="GitHub token exchange failed")
            
            tokens = token_res.json()
            access_token = tokens.get("access_token")
            if not access_token:
                raise HTTPException(status_code=400, detail="Invalid code or GitHub settings configuration")

            # Fetch user profile
            profile_res = await client.get(
                "https://api.github.com/user",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            if not profile_res.is_success:
                raise HTTPException(status_code=400, detail="Failed to fetch profile from GitHub")
            
            profile = profile_res.json()
            name = profile.get("login") or profile.get("name") or "GITHUB_USER"

            # The profile email carries no verified flag, so check the full list
            email_res = await client.get(
                "https://api.github.com/user/emails",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            if not email_res.is_success:
                raise HTTPException(status_code=400, detail="Failed to fetch email addresses from GitHub")
            email = pick_verified_email(email_res.json(), preferred=profile.get("email"))

    if not email:
        raise HTTPException(status_code=400, detail="No verified email found on this GitHub account")

    # Find or create user
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if not user:
        callsign = await generate_unique_callsign(name, db)
        user = User(
            callsign=callsign,
            email=email,
            hashed_password=None,
            team_role=TeamRole.BLUE,
            is_verified=True,
            last_login=datetime.utcnow(),
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        user.last_login = datetime.utcnow()
        await db.commit()

    jwt_access = create_access_token({"sub": user.id, "role": user.team_role})
    jwt_refresh = create_refresh_token({"sub": user.id})

    return RedirectResponse(
        url=f"{settings.FRONTEND_URL}/dualops-login.html?token={jwt_access}&refresh_token={jwt_refresh}"
    )

