"""
Tests for classifier factory.
"""

import pytest
from unittest.mock import Mock
from app.services.classifiers.factory import get_classifier, get_classifier_info
from app.services.classifiers.agent_sdk_classifier import AgentSDKClassifier
from app.services.classifiers.api_classifier import APIClassifier
from app.config import Settings


class TestClassifierFactory:
    """Test suite for classifier factory."""

    def test_get_api_classifier(self):
        """Test getting API classifier."""
        config = Settings(
            classification_provider="api",
            anthropic_api_key="test-key",
        )

        classifier = get_classifier(config)

        assert isinstance(classifier, APIClassifier)
        assert classifier.get_provider_name() == "api"

    def test_get_api_classifier_without_key_raises_error(self):
        """Test that API classifier requires API key."""
        config = Settings(
            classification_provider="api",
            anthropic_api_key="",
        )

        with pytest.raises(ValueError, match="ANTHROPIC_API_KEY is required"):
            get_classifier(config)

    def test_get_agent_sdk_classifier(self):
        """Test getting Agent SDK classifier."""
        config = Settings(
            classification_provider="agent_sdk",
            anthropic_api_key="test-key",
        )

        classifier = get_classifier(config)

        assert isinstance(classifier, AgentSDKClassifier)
        assert classifier.get_provider_name() == "agent_sdk"

    def test_get_agent_sdk_classifier_without_key_raises_error(self):
        """Test that Agent SDK currently requires API key."""
        config = Settings(
            classification_provider="agent_sdk",
            anthropic_api_key="",
        )

        # Currently Agent SDK also requires API key
        with pytest.raises(ValueError, match="ANTHROPIC_API_KEY"):
            get_classifier(config)

    def test_unknown_provider_raises_error(self):
        """Test that unknown provider raises error."""
        config = Settings(
            classification_provider="unknown",
            anthropic_api_key="test-key",
        )

        with pytest.raises(ValueError, match="Unknown classification provider"):
            get_classifier(config)

    def test_get_classifier_info_agent_sdk(self):
        """Test getting info for Agent SDK classifier."""
        config = Settings(
            classification_provider="agent_sdk",
            anthropic_api_key="test-key",
        )

        info = get_classifier_info(config)

        assert info["provider"] == "agent_sdk"
        assert info["configured"] == True
        assert info["ready"] == True
        assert "Agent SDK" in info["message"]

    def test_get_classifier_info_api_configured(self):
        """Test getting info for configured API classifier."""
        config = Settings(
            classification_provider="api",
            anthropic_api_key="test-key",
        )

        info = get_classifier_info(config)

        assert info["provider"] == "api"
        assert info["configured"] == True
        assert info["ready"] == True
        assert "ready" in info["message"]

    def test_get_classifier_info_api_not_configured(self):
        """Test getting info for unconfigured API classifier."""
        config = Settings(
            classification_provider="api",
            anthropic_api_key="",
        )

        info = get_classifier_info(config)

        assert info["provider"] == "api"
        assert info["configured"] == False
        assert info["ready"] == False
        assert "requires" in info["message"]

    def test_get_classifier_info_unknown_provider(self):
        """Test getting info for unknown provider."""
        config = Settings(
            classification_provider="unknown",
            anthropic_api_key="",
        )

        info = get_classifier_info(config)

        assert info["provider"] == "unknown"
        assert info["configured"] == False
        assert info["ready"] == False
        assert "Unknown provider" in info["message"]
