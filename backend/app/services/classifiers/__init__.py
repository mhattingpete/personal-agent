"""Email classification services."""

from app.services.classifiers.base import (
    EmailClassifier,
    ClassificationResult,
    EmailData,
)
from app.services.classifiers.factory import get_classifier, get_classifier_info
from app.services.classifiers.agent_sdk_classifier import AgentSDKClassifier
from app.services.classifiers.api_classifier import APIClassifier

__all__ = [
    "EmailClassifier",
    "ClassificationResult",
    "EmailData",
    "get_classifier",
    "get_classifier_info",
    "AgentSDKClassifier",
    "APIClassifier",
]
