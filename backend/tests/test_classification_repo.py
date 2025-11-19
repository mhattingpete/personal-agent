"""
Tests for ClassificationRepository.
"""

import pytest
from datetime import datetime, timedelta
from app.repositories.classification_repo import ClassificationRepository
from app.services.classifiers.base import ClassificationResult


class TestClassificationRepository:
    """Test suite for ClassificationRepository."""

    @pytest.mark.asyncio
    async def test_save_and_get_classification(self, db_session, sample_classification_result):
        """Test saving and retrieving a classification."""
        repo = ClassificationRepository(db_session)

        # Save classification
        await repo.save_classification(
            email_id="test-123",
            result=sample_classification_result,
            provider="api",
        )

        # Retrieve classification
        result = await repo.get_classification("test-123")

        assert result is not None
        assert result.requires_response == sample_classification_result.requires_response
        assert result.confidence == sample_classification_result.confidence
        assert result.reasoning == sample_classification_result.reasoning
        assert result.model_version == sample_classification_result.model_version

    @pytest.mark.asyncio
    async def test_get_nonexistent_classification(self, db_session):
        """Test getting a classification that doesn't exist."""
        repo = ClassificationRepository(db_session)

        result = await repo.get_classification("nonexistent-id")
        assert result is None

    @pytest.mark.asyncio
    async def test_upsert_classification(self, db_session, sample_classification_result):
        """Test updating an existing classification."""
        repo = ClassificationRepository(db_session)

        # Save initial
        await repo.save_classification(
            email_id="test-123",
            result=sample_classification_result,
            provider="api",
        )

        # Update with new result
        updated_result = ClassificationResult(
            requires_response=False,
            confidence=0.95,
            reasoning="Updated reasoning",
            model_version="claude-3-5-sonnet-20241022",
        )

        await repo.save_classification(
            email_id="test-123",
            result=updated_result,
            provider="agent_sdk",
        )

        # Verify update
        result = await repo.get_classification("test-123")
        assert result is not None
        assert result.requires_response == False
        assert result.confidence == 0.95
        assert result.reasoning == "Updated reasoning"

    @pytest.mark.asyncio
    async def test_batch_get_classifications(self, db_session, sample_classification_result):
        """Test batch retrieval of classifications."""
        repo = ClassificationRepository(db_session)

        # Save multiple classifications
        email_ids = ["email-1", "email-2", "email-3"]
        for email_id in email_ids:
            await repo.save_classification(
                email_id=email_id,
                result=sample_classification_result,
                provider="api",
            )

        # Batch get (including one that doesn't exist)
        results = await repo.batch_get_classifications(
            email_ids + ["nonexistent"]
        )

        assert len(results) == 3
        assert "email-1" in results
        assert "email-2" in results
        assert "email-3" in results
        assert "nonexistent" not in results

    @pytest.mark.asyncio
    async def test_batch_save_classifications(self, db_session):
        """Test batch saving of classifications."""
        repo = ClassificationRepository(db_session)

        classifications = {
            "email-1": (
                ClassificationResult(
                    requires_response=True,
                    confidence=0.9,
                    reasoning="Reason 1",
                    model_version="test",
                ),
                "api",
            ),
            "email-2": (
                ClassificationResult(
                    requires_response=False,
                    confidence=0.8,
                    reasoning="Reason 2",
                    model_version="test",
                ),
                "agent_sdk",
            ),
        }

        await repo.batch_save_classifications(classifications)

        # Verify both were saved
        results = await repo.batch_get_classifications(["email-1", "email-2"])
        assert len(results) == 2
        assert results["email-1"].requires_response == True
        assert results["email-2"].requires_response == False

    @pytest.mark.asyncio
    async def test_cache_expiration(self, db_session, sample_classification_result):
        """Test that expired cache is not returned."""
        repo = ClassificationRepository(db_session)

        # Save classification
        await repo.save_classification(
            email_id="test-123",
            result=sample_classification_result,
            provider="api",
        )

        # Should exist with default TTL
        result = await repo.get_classification("test-123", ttl_days=7)
        assert result is not None

        # Should not exist with 0 TTL (expired)
        result = await repo.get_classification("test-123", ttl_days=0)
        assert result is None

    @pytest.mark.asyncio
    async def test_get_stats(self, db_session):
        """Test getting classification statistics."""
        repo = ClassificationRepository(db_session)

        # Save some classifications
        for i in range(5):
            result = ClassificationResult(
                requires_response=(i % 2 == 0),  # 3 True, 2 False
                confidence=0.9,
                reasoning=f"Test {i}",
                model_version="test",
            )
            await repo.save_classification(
                email_id=f"email-{i}",
                result=result,
                provider="api" if i < 3 else "agent_sdk",
            )

        stats = await repo.get_stats()

        assert stats["total_classifications"] == 5
        assert stats["requires_response_count"] == 3
        assert stats["by_provider"]["api"] == 3
        assert stats["by_provider"]["agent_sdk"] == 2
        assert 55 < stats["requires_response_percentage"] < 65  # ~60%
