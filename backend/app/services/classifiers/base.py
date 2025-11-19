"""
Abstract base class for email classifiers.

Defines the interface that all classifiers (Agent SDK and direct API) must implement.
This allows us to easily switch between providers without changing the calling code.
"""

from abc import ABC, abstractmethod
from typing import Optional
from pydantic import BaseModel


class ClassificationResult(BaseModel):
    """
    Result of email classification.

    Attributes:
        requires_response: Whether the email requires a response or action
        confidence: Confidence score (0.0 to 1.0), where 1.0 is highest confidence
        reasoning: AI's explanation for why it made this classification
        model_version: The specific model used for classification (e.g., "claude-3-5-sonnet-20241022")
    """

    requires_response: bool
    confidence: float  # 0.0 to 1.0
    reasoning: str
    model_version: Optional[str] = None


class EmailData(BaseModel):
    """
    Email data structure for classification.

    Contains all relevant email information needed for AI to make an informed
    classification decision.
    """

    email_id: str
    subject: str
    body: str  # Full email body
    from_email: str
    from_name: str
    to_recipients: Optional[list[str]] = None
    cc_recipients: Optional[list[str]] = None
    received_time: str  # ISO format datetime
    importance: Optional[str] = None  # "normal", "high", "low"
    has_attachments: bool = False


class EmailClassifier(ABC):
    """
    Abstract base class for email classification providers.

    All classifier implementations (Agent SDK, direct API) must inherit from this
    class and implement the required methods.
    """

    @abstractmethod
    async def classify_email(self, email: EmailData) -> ClassificationResult:
        """
        Classify a single email.

        Args:
            email: Email data to classify

        Returns:
            ClassificationResult with requires_response, confidence, and reasoning

        Raises:
            Exception if classification fails
        """
        pass

    @abstractmethod
    async def classify_emails_batch(
        self, emails: list[EmailData]
    ) -> list[ClassificationResult]:
        """
        Classify multiple emails in a batch (cost optimization).

        Args:
            emails: List of email data to classify

        Returns:
            List of ClassificationResult, in same order as input emails

        Raises:
            Exception if classification fails
        """
        pass

    @abstractmethod
    def get_provider_name(self) -> str:
        """
        Get the provider name for this classifier.

        Returns:
            Provider name: "agent_sdk" or "api"
        """
        pass
