"""
DUALOPS.AI — Database Connection
==================================
Async SQLAlchemy setup. Uses SQLite for dev, PostgreSQL for production.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


# ── ENGINE ──
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
    # For SQLite only:
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
)

# ── SESSION FACTORY ──
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ── BASE MODEL CLASS ──
class Base(DeclarativeBase):
    pass


# ── CREATE ALL TABLES ──
async def create_tables():
    """Create all database tables on startup."""
    async with engine.begin() as conn:
        from app.models import user, operator_session, live_feed  # noqa: import all models
        await conn.run_sync(Base.metadata.create_all)


# ── DEPENDENCY: get DB session ──
async def get_db() -> AsyncSession:
    """FastAPI dependency to get a database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
