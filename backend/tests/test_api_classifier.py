"""
Tests for APIClassifier.
"""

import pytest
from unittest.mock import Mock, patch
from app.services.classifiers.api_classifier import APIClassifier
from app.services.classifiers.base import EmailData, ClassificationResult


class TestAPIClassifier:
    """Test suite for APIClassifier."""

    def test_init_requires_api_key(self):
        """Test that APIClassifier requires an API key."""
        with pytest.raises(ValueError, match="API key is required"):
            APIClassifier(api_key="")

    def test_init_with_api_key(self):
        """Test that APIClassifier initializes with valid API key."""
        classifier = APIClassifier(api_key="test-key")
        assert classifier.get_provider_name() == "api"

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_classify_email_success(self, mock_anthropic_class, sample_email_data):
        """Test successful email classification."""
        # Mock Anthropic client
        mock_client = Mock()
        mock_response = Mock()
        mock_response.content = [
            Mock(text='{"requires_response": true, "confidence": 0.9, "reasoning": "Direct question"}')
        ]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_class.return_value = mock_client

        # Create classifier and classify
        classifier = APIClassifier(api_key="test-key")
        result = await classifier.classify_email(sample_email_data)

        # Verify result
        assert isinstance(result, ClassificationResult)
        assert result.requires_response == True
        assert result.confidence == 0.9
        assert "Direct question" in result.reasoning
        assert result.model_version == "claude-3-5-sonnet-20241022"

        # Verify API was called correctly
        mock_client.messages.create.assert_called_once()
        call_kwargs = mock_client.messages.create.call_args[1]
        assert call_kwargs["model"] == "claude-3-5-sonnet-20241022"
        assert call_kwargs["temperature"] == 0.0

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_classify_email_with_markdown_response(self, mock_anthropic_class, sample_email_data):
        """Test classification with markdown-formatted response."""
        mock_client = Mock()
        mock_response = Mock()
        # Response wrapped in markdown code block
        mock_response.content = [
            Mock(text='```json\n{"requires_response": false, "confidence": 0.95, "reasoning": "Newsletter"}\n```')
        ]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_class.return_value = mock_client

        classifier = APIClassifier(api_key="test-key")
        result = await classifier.classify_email(sample_email_data)

        assert result.requires_response == False
        assert result.confidence == 0.95
        assert "Newsletter" in result.reasoning

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_classify_email_parsing_failure_fallback(self, mock_anthropic_class, sample_email_data):
        """Test fallback when response parsing fails."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.content = [Mock(text='invalid json response')]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_class.return_value = mock_client

        classifier = APIClassifier(api_key="test-key")
        result = await classifier.classify_email(sample_email_data)

        # Should fallback to conservative classification
        assert result.requires_response == True  # Conservative fallback
        assert result.confidence == 0.5
        assert "Failed to parse" in result.reasoning

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_classify_emails_batch(self, mock_anthropic_class, sample_email_data, sample_email_data_no_response):
        """Test batch classification."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.content = [
            Mock(text='[{"requires_response": true, "confidence": 0.9, "reasoning": "Question"}, {"requires_response": false, "confidence": 0.8, "reasoning": "Newsletter"}]')
        ]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_class.return_value = mock_client

        classifier = APIClassifier(api_key="test-key")
        results = await classifier.classify_emails_batch([sample_email_data, sample_email_data_no_response])

        assert len(results) == 2
        assert results[0].requires_response == True
        assert results[1].requires_response == False
        assert results[0].confidence == 0.9
        assert results[1].confidence == 0.8

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_classify_empty_batch(self, mock_anthropic_class):
        """Test batch classification with empty list."""
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        classifier = APIClassifier(api_key="test-key")
        results = await classifier.classify_emails_batch([])

        assert results == []
        mock_client.messages.create.assert_not_called()

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_classify_single_item_batch(self, mock_anthropic_class, sample_email_data):
        """Test batch classification with single item (should use single method)."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.content = [
            Mock(text='{"requires_response": true, "confidence": 0.9, "reasoning": "Test"}')
        ]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_class.return_value = mock_client

        classifier = APIClassifier(api_key="test-key")
        results = await classifier.classify_emails_batch([sample_email_data])

        assert len(results) == 1
        assert results[0].requires_response == True

    @pytest.mark.asyncio
    @patch('app.services.classifiers.api_classifier.Anthropic')
    async def test_batch_parsing_failure_fallback(self, mock_anthropic_class, sample_email_data, sample_email_data_no_response):
        """Test fallback when batch response parsing fails."""
        mock_client = Mock()
        mock_response = Mock()
        mock_response.content = [Mock(text='invalid batch response')]
        mock_client.messages.create.return_value = mock_response
        mock_anthropic_class.return_value = mock_client

        classifier = APIClassifier(api_key="test-key")
        results = await classifier.classify_emails_batch([sample_email_data, sample_email_data_no_response])

        # Should return conservative fallbacks for all
        assert len(results) == 2
        assert all(r.requires_response == True for r in results)
        assert all(r.confidence == 0.5 for r in results)
        assert all("Batch parsing failed" in r.reasoning for r in results)
