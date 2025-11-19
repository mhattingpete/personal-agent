"""
Classification repository for database operations.

Handles caching and retrieval of email classification results to minimize
API usage and costs.
"""

from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db_models import EmailClassification
from app.services.classifiers.base import ClassificationResult


class ClassificationRepository:
    """Repository for email classification database operations."""

    DEFAULT_TTL_DAYS = 7  # Cache classifications for 7 days

    def __init__(self, db_session: AsyncSession):
        """
        Initialize repository with database session.

        Args:
            db_session: SQLAlchemy async session
        """
        self.db = db_session

    async def get_classification(
        self, email_id: str, ttl_days: int = DEFAULT_TTL_DAYS
    ) -> Optional[ClassificationResult]:
        """
        Get cached classification for an email.

        Args:
            email_id: Unique email identifier from Microsoft Graph
            ttl_days: Time-to-live in days (default: 7)

        Returns:
            ClassificationResult if valid cache exists, None otherwise
        """
        # Query for classification
        stmt = select(EmailClassification).where(
            EmailClassification.email_id == email_id
        )
        result = await self.db.execute(stmt)
        classification = result.scalar_one_or_none()

        if not classification:
            return None

        # Check if cache is still valid
        if not classification.is_cache_valid(ttl_days):
            # Cache expired, delete it
            await self.db.delete(classification)
            await self.db.commit()
            return None

        # Return as ClassificationResult
        return ClassificationResult(
            requires_response=classification.requires_response,
            confidence=classification.confidence or 0.0,
            reasoning=classification.reasoning or "",
            model_version=classification.model_version,
        )

    async def save_classification(
        self,
        email_id: str,
        result: ClassificationResult,
        provider: str,
    ) -> None:
        """
        Save classification result to database (upsert).

        Args:
            email_id: Unique email identifier
            result: Classification result to save
            provider: Provider name ("agent_sdk" or "api")
        """
        # Check if already exists
        stmt = select(EmailClassification).where(
            EmailClassification.email_id == email_id
        )
        db_result = await self.db.execute(stmt)
        existing = db_result.scalar_one_or_none()

        if existing:
            # Update existing
            existing.requires_response = result.requires_response
            existing.confidence = result.confidence
            existing.reasoning = result.reasoning
            existing.classified_at = datetime.utcnow()
            existing.provider = provider
            existing.model_version = result.model_version
        else:
            # Create new
            classification = EmailClassification(
                email_id=email_id,
                requires_response=result.requires_response,
                confidence=result.confidence,
                reasoning=result.reasoning,
                classified_at=datetime.utcnow(),
                provider=provider,
                model_version=result.model_version,
            )
            self.db.add(classification)

        await self.db.commit()

    async def batch_get_classifications(
        self, email_ids: list[str], ttl_days: int = DEFAULT_TTL_DAYS
    ) -> dict[str, ClassificationResult]:
        """
        Get cached classifications for multiple emails efficiently.

        Args:
            email_ids: List of email IDs to fetch
            ttl_days: Time-to-live in days

        Returns:
            Dictionary mapping email_id to ClassificationResult
            (only includes emails with valid cache)
        """
        if not email_ids:
            return {}

        # Query all matching classifications
        stmt = select(EmailClassification).where(
            EmailClassification.email_id.in_(email_ids)
        )
        result = await self.db.execute(stmt)
        classifications = result.scalars().all()

        # Build result dictionary, filtering expired cache
        results = {}
        expired_ids = []

        for classification in classifications:
            if classification.is_cache_valid(ttl_days):
                results[classification.email_id] = ClassificationResult(
                    requires_response=classification.requires_response,
                    confidence=classification.confidence or 0.0,
                    reasoning=classification.reasoning or "",
                    model_version=classification.model_version,
                )
            else:
                expired_ids.append(classification.email_id)

        # Clean up expired cache entries
        if expired_ids:
            delete_stmt = select(EmailClassification).where(
                EmailClassification.email_id.in_(expired_ids)
            )
            delete_result = await self.db.execute(delete_stmt)
            for expired in delete_result.scalars():
                await self.db.delete(expired)
            await self.db.commit()

        return results

    async def batch_save_classifications(
        self,
        classifications: dict[str, tuple[ClassificationResult, str]],
    ) -> None:
        """
        Save multiple classifications efficiently.

        Args:
            classifications: Dict mapping email_id to (ClassificationResult, provider)
        """
        if not classifications:
            return

        # Get existing classifications
        email_ids = list(classifications.keys())
        stmt = select(EmailClassification).where(
            EmailClassification.email_id.in_(email_ids)
        )
        result = await self.db.execute(stmt)
        existing_map = {c.email_id: c for c in result.scalars().all()}

        # Update or create
        for email_id, (classification_result, provider) in classifications.items():
            if email_id in existing_map:
                # Update existing
                existing = existing_map[email_id]
                existing.requires_response = classification_result.requires_response
                existing.confidence = classification_result.confidence
                existing.reasoning = classification_result.reasoning
                existing.classified_at = datetime.utcnow()
                existing.provider = provider
                existing.model_version = classification_result.model_version
            else:
                # Create new
                new_classification = EmailClassification(
                    email_id=email_id,
                    requires_response=classification_result.requires_response,
                    confidence=classification_result.confidence,
                    reasoning=classification_result.reasoning,
                    classified_at=datetime.utcnow(),
                    provider=provider,
                    model_version=classification_result.model_version,
                )
                self.db.add(new_classification)

        await self.db.commit()

    async def get_stats(self) -> dict:
        """
        Get classification statistics.

        Returns:
            Dictionary with stats (total, by provider, cache age, etc.)
        """
        from sqlalchemy import func

        # Total classifications
        total_stmt = select(func.count(EmailClassification.id))
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        # By provider
        provider_stmt = select(
            EmailClassification.provider,
            func.count(EmailClassification.id),
        ).group_by(EmailClassification.provider)
        provider_result = await self.db.execute(provider_stmt)
        by_provider = {row[0]: row[1] for row in provider_result}

        # Requiring response
        requires_stmt = select(func.count(EmailClassification.id)).where(
            EmailClassification.requires_response == True
        )
        requires_result = await self.db.execute(requires_stmt)
        requires_response_count = requires_result.scalar() or 0

        return {
            "total_classifications": total,
            "by_provider": by_provider,
            "requires_response_count": requires_response_count,
            "requires_response_percentage": (
                (requires_response_count / total * 100) if total > 0 else 0
            ),
        }

    async def delete_classification(self, email_id: str) -> bool:
        """
        Delete cached classification for an email.

        This forces the email to be reclassified on next request.

        Args:
            email_id: Email ID to delete classification for

        Returns:
            True if deleted, False if not found
        """
        stmt = select(EmailClassification).where(
            EmailClassification.email_id == email_id
        )
        result = await self.db.execute(stmt)
        classification = result.scalar_one_or_none()

        if classification:
            await self.db.delete(classification)
            await self.db.commit()
            return True

        return False
