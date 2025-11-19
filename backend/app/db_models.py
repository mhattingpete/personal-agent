"""
SQLAlchemy database models for caching and storage.

Includes:
- Email classification results with AI reasoning
- Time entry suggestions based on calendar and Excel allocations
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, Text
from app.database import Base


class EmailClassification(Base):
    """
    Stores AI classification results for emails.

    Each classification includes:
    - whether the email requires a response
    - confidence score (0.0 to 1.0)
    - reasoning provided by the AI model
    - which provider was used (agent_sdk or api)
    - model version for tracking changes over time
    """

    __tablename__ = "email_classifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email_id = Column(String, unique=True, nullable=False, index=True)
    requires_response = Column(Boolean, nullable=False)
    confidence = Column(Float, nullable=True)  # 0.0 to 1.0
    reasoning = Column(Text, nullable=True)  # AI's explanation
    classified_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    provider = Column(String, nullable=False)  # 'agent_sdk' or 'api'
    model_version = Column(String, nullable=True)  # e.g., 'claude-3-5-sonnet-20241022'

    def __repr__(self) -> str:
        return (
            f"<EmailClassification("
            f"email_id={self.email_id}, "
            f"requires_response={self.requires_response}, "
            f"confidence={self.confidence}, "
            f"provider={self.provider}"
            f")>"
        )

    def is_cache_valid(self, ttl_days: int = 7) -> bool:
        """
        Check if this classification is still valid based on TTL.

        Args:
            ttl_days: Time-to-live in days (default: 7)

        Returns:
            True if classification is less than ttl_days old
        """
        age = datetime.utcnow() - self.classified_at
        return age.days < ttl_days


class TimeEntrySuggestion(Base):
    """
    Stores calculated time entry suggestions based on calendar events and Excel allocations.

    Each suggestion includes:
    - the date for which the suggestion was calculated
    - project/task name from Excel allocation
    - calculated hours (7.4h base - meeting time)
    - meeting time that was subtracted
    - allocation percentage from Excel
    """

    __tablename__ = "time_entry_suggestions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(String, nullable=False, index=True)  # YYYY-MM-DD format
    project_name = Column(String, nullable=False)
    suggested_hours = Column(Float, nullable=False)  # Calculated available hours
    meeting_hours = Column(Float, nullable=False)  # Total meeting time subtracted
    allocation_percent = Column(Float, nullable=False)  # From Excel (0.0 to 1.0)
    excel_file_path = Column(String, nullable=True)  # SharePoint path used
    calculated_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return (
            f"<TimeEntrySuggestion("
            f"date={self.date}, "
            f"project={self.project_name}, "
            f"hours={self.suggested_hours}"
            f")>"
        )

    def is_cache_valid(self, ttl_days: int = 7) -> bool:
        """
        Check if this suggestion is still valid based on TTL.

        Args:
            ttl_days: Time-to-live in days (default: 7)

        Returns:
            True if suggestion is less than ttl_days old
        """
        age = datetime.utcnow() - self.calculated_at
        return age.days < ttl_days
