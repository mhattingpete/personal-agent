"""
Time entry repository for database operations.

Handles caching and retrieval of time entry suggestions to avoid
recalculating the same suggestions repeatedly.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.db_models import TimeEntrySuggestion


class TimeEntryRepository:
    """Repository for time entry suggestion database operations."""

    DEFAULT_TTL_DAYS = 7  # Cache suggestions for 7 days

    def __init__(self, db_session: AsyncSession):
        """
        Initialize repository with database session.

        Args:
            db_session: SQLAlchemy async session
        """
        self.db = db_session

    async def get_suggestions_for_date(
        self, date: str, ttl_days: int = DEFAULT_TTL_DAYS
    ) -> list[TimeEntrySuggestion]:
        """
        Get cached time entry suggestions for a specific date.

        Args:
            date: Date in YYYY-MM-DD format
            ttl_days: Time-to-live in days (default: 7)

        Returns:
            List of TimeEntrySuggestion objects, empty list if no valid cache
        """
        # Query for suggestions on this date
        stmt = select(TimeEntrySuggestion).where(TimeEntrySuggestion.date == date)
        result = await self.db.execute(stmt)
        suggestions = result.scalars().all()

        if not suggestions:
            return []

        # Filter out expired suggestions
        valid_suggestions = []
        expired_ids = []

        for suggestion in suggestions:
            if suggestion.is_cache_valid(ttl_days):
                valid_suggestions.append(suggestion)
            else:
                expired_ids.append(suggestion.id)

        # Clean up expired cache entries
        if expired_ids:
            delete_stmt = delete(TimeEntrySuggestion).where(
                TimeEntrySuggestion.id.in_(expired_ids)
            )
            await self.db.execute(delete_stmt)
            await self.db.commit()

        return valid_suggestions

    async def save_suggestions(
        self, date: str, suggestions: list[dict], excel_file_path: Optional[str] = None
    ) -> None:
        """
        Save time entry suggestions for a date (replaces existing).

        Args:
            date: Date in YYYY-MM-DD format
            suggestions: List of dicts with keys:
                - project_name: str
                - suggested_hours: float
                - meeting_hours: float
                - allocation_percent: float
            excel_file_path: Optional SharePoint file path used
        """
        # Delete existing suggestions for this date
        delete_stmt = delete(TimeEntrySuggestion).where(
            TimeEntrySuggestion.date == date
        )
        await self.db.execute(delete_stmt)

        # Create new suggestions
        for suggestion_data in suggestions:
            suggestion = TimeEntrySuggestion(
                date=date,
                project_name=suggestion_data["project_name"],
                suggested_hours=suggestion_data["suggested_hours"],
                meeting_hours=suggestion_data["meeting_hours"],
                allocation_percent=suggestion_data["allocation_percent"],
                excel_file_path=excel_file_path,
                calculated_at=datetime.utcnow(),
            )
            self.db.add(suggestion)

        await self.db.commit()

    async def clear_suggestions_for_date(self, date: str) -> int:
        """
        Clear all cached suggestions for a specific date.

        Args:
            date: Date in YYYY-MM-DD format

        Returns:
            Number of suggestions deleted
        """
        stmt = select(TimeEntrySuggestion).where(TimeEntrySuggestion.date == date)
        result = await self.db.execute(stmt)
        suggestions = result.scalars().all()

        count = len(suggestions)
        for suggestion in suggestions:
            await self.db.delete(suggestion)

        await self.db.commit()
        return count

    async def clear_all_expired(self, ttl_days: int = DEFAULT_TTL_DAYS) -> int:
        """
        Clear all expired suggestions across all dates.

        Args:
            ttl_days: Time-to-live in days

        Returns:
            Number of suggestions deleted
        """
        stmt = select(TimeEntrySuggestion)
        result = await self.db.execute(stmt)
        all_suggestions = result.scalars().all()

        expired_ids = [
            s.id for s in all_suggestions if not s.is_cache_valid(ttl_days)
        ]

        if expired_ids:
            delete_stmt = delete(TimeEntrySuggestion).where(
                TimeEntrySuggestion.id.in_(expired_ids)
            )
            await self.db.execute(delete_stmt)
            await self.db.commit()

        return len(expired_ids)
