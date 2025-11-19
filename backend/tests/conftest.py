"""
Pytest configuration and fixtures.
"""

import pytest
import pytest_asyncio
import asyncio
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from app.database import Base
from app.services.classifiers.base import EmailData, ClassificationResult


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    """
    Create a test database session.

    Uses in-memory SQLite database for fast, isolated tests.
    """
    # Use in-memory database for tests
    test_engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
    )

    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    TestSessionLocal = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with TestSessionLocal() as session:
        yield session

    # Cleanup
    await test_engine.dispose()


@pytest.fixture
def sample_email_data():
    """Sample email data for testing."""
    return EmailData(
        email_id="test-email-123",
        subject="Can you review this PR?",
        body="Hi, I've created a pull request for the new feature. Could you review it when you have a chance? Thanks!",
        from_email="colleague@example.com",
        from_name="John Colleague",
        to_recipients=["me@example.com"],
        cc_recipients=[],
        received_time="2025-01-15T10:00:00Z",
        importance="normal",
        has_attachments=False,
    )


@pytest.fixture
def sample_email_data_no_response():
    """Sample email data that doesn't require response."""
    return EmailData(
        email_id="test-email-456",
        subject="Newsletter: Weekly Updates",
        body="Here are this week's updates from the team. No action required.",
        from_email="noreply@newsletter.com",
        from_name="Team Newsletter",
        to_recipients=["me@example.com"],
        cc_recipients=[],
        received_time="2025-01-15T09:00:00Z",
        importance="low",
        has_attachments=False,
    )


@pytest.fixture
def sample_classification_result():
    """Sample classification result."""
    return ClassificationResult(
        requires_response=True,
        confidence=0.9,
        reasoning="Email contains a direct question requesting PR review",
        model_version="claude-3-5-sonnet-20241022",
    )


@pytest.fixture
def mock_anthropic_response():
    """Mock response from Anthropic API."""
    class MockMessage:
        def __init__(self):
            self.content = [
                type('obj', (object,), {
                    'text': '{"requires_response": true, "confidence": 0.9, "reasoning": "Direct question asking for review"}'
                })()
            ]

    return MockMessage()
