"""
Database connection and session management for email classification.

Uses SQLite with async support (aiosqlite) for storing classification cache
and user feedback. Database file is stored at ~/.personal-agent/personal-agent.db
"""

from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from typing import AsyncGenerator

# Database file location
DB_DIR = Path.home() / ".personal-agent"
DB_PATH = DB_DIR / "personal-agent.db"

# Ensure directory exists
DB_DIR.mkdir(exist_ok=True)

# SQLite database URL with async driver
DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH}"

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Set to True for SQL query logging during development
    future=True,
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI endpoints to get database session.

    Usage in FastAPI:
        @app.get("/endpoint")
        async def endpoint(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """
    Initialize database tables.
    Called during application startup.
    """
    async with engine.begin() as conn:
        # Create all tables defined by models
        await conn.run_sync(Base.metadata.create_all)
