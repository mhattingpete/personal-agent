"""
Direct Claude API classifier.

Uses Anthropic's Claude API with user's own API key for email classification.
This is a straightforward implementation using the Messages API.
"""

import json
from typing import Optional
from anthropic import Anthropic
from app.services.classifiers.base import (
    EmailClassifier,
    ClassificationResult,
    EmailData,
)


class APIClassifier(EmailClassifier):
    """
    Email classifier using direct Anthropic API.

    Requires user's own ANTHROPIC_API_KEY.
    """

    MODEL = "claude-3-5-sonnet-20241022"

    def __init__(self, api_key: str):
        """
        Initialize API classifier.

        Args:
            api_key: Anthropic API key

        Raises:
            ValueError: If API key is empty
        """
        if not api_key:
            raise ValueError("API key is required for API classifier")

        self.client = Anthropic(api_key=api_key)

    def get_provider_name(self) -> str:
        """Get provider name."""
        return "api"

    async def classify_email(self, email: EmailData) -> ClassificationResult:
        """
        Classify a single email using Claude API.

        Args:
            email: Email data to classify

        Returns:
            ClassificationResult with classification decision and reasoning
        """
        prompt = self._build_classification_prompt(email)

        # Call Claude API
        response = self.client.messages.create(
            model=self.MODEL,
            max_tokens=1024,
            temperature=0.0,  # Deterministic for consistency
            system=self._get_system_prompt(),
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        # Parse response
        result_text = response.content[0].text
        result = self._parse_response(result_text)

        result.model_version = self.MODEL
        return result

    async def classify_emails_batch(
        self, emails: list[EmailData]
    ) -> list[ClassificationResult]:
        """
        Classify multiple emails in batch.

        For API classifier, we batch them in a single prompt to save cost.

        Args:
            emails: List of emails to classify

        Returns:
            List of ClassificationResults in same order as input
        """
        if not emails:
            return []

        if len(emails) == 1:
            return [await self.classify_email(emails[0])]

        # Build batch prompt
        prompt = self._build_batch_prompt(emails)

        response = self.client.messages.create(
            model=self.MODEL,
            max_tokens=4096,  # More tokens for batch processing
            temperature=0.0,
            system=self._get_system_prompt(),
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        # Parse batch response
        result_text = response.content[0].text
        results = self._parse_batch_response(result_text, len(emails))

        # Set model version
        for result in results:
            result.model_version = self.MODEL

        return results

    def _get_system_prompt(self) -> str:
        """Get system prompt for classification task."""
        return """You are an expert email triage assistant. Your job is to determine if an email requires a response or action from the user.

Classify an email as REQUIRES RESPONSE (true) if:
1. It contains direct questions addressed to the user
2. It requests the user to do something (approve, review, complete a task, etc.)
3. It has time-sensitive requests with deadlines or urgency
4. The user is in the "To" field (not just CC'd) and the email expects engagement

Classify as DOES NOT REQUIRE RESPONSE (false) if:
- It's automated/newsletter/notification
- It's purely informational with no action needed
- The user is only CC'd and others are handling it
- It's a confirmation or receipt

Consider context carefully - some informational emails may still require acknowledgment."""

    def _build_classification_prompt(self, email: EmailData) -> str:
        """Build prompt for single email classification."""
        return f"""Classify this email:

Subject: {email.subject}
From: {email.from_name} <{email.from_email}>
To: {', '.join(email.to_recipients) if email.to_recipients else 'Unknown'}
{f'CC: {", ".join(email.cc_recipients)}' if email.cc_recipients else ''}
Importance: {email.importance or 'normal'}
Has Attachments: {email.has_attachments}

Body:
{email.body[:2000]}  # Limit to first 2000 chars

Respond in this exact JSON format:
{{
    "requires_response": true/false,
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}}"""

    def _build_batch_prompt(self, emails: list[EmailData]) -> str:
        """Build prompt for batch classification."""
        emails_text = []
        for i, email in enumerate(emails, 1):
            emails_text.append(f"""
Email #{i}:
Subject: {email.subject}
From: {email.from_name} <{email.from_email}>
Body: {email.body[:1000]}  # Shorter for batch
---""")

        return f"""Classify these {len(emails)} emails:

{''.join(emails_text)}

Respond with a JSON array of classifications in the same order:
[
    {{"requires_response": true/false, "confidence": 0.0-1.0, "reasoning": "..."}},
    ...
]"""

    def _parse_response(self, response_text: str) -> ClassificationResult:
        """Parse single classification response."""
        try:
            # Try to extract JSON from response
            response_text = response_text.strip()

            # Handle cases where response might have markdown code blocks
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()

            data = json.loads(response_text)
            return ClassificationResult(
                requires_response=bool(data["requires_response"]),
                confidence=float(data["confidence"]),
                reasoning=str(data["reasoning"]),
            )
        except Exception as e:
            # Fallback: conservative classification
            return ClassificationResult(
                requires_response=True,  # Err on the side of caution
                confidence=0.5,
                reasoning=f"Failed to parse response: {e}. Classified as requiring response to be safe.",
            )

    def _parse_batch_response(
        self, response_text: str, expected_count: int
    ) -> list[ClassificationResult]:
        """Parse batch classification response."""
        try:
            # Try to extract JSON array from response
            response_text = response_text.strip()

            # Handle markdown code blocks
            if "```json" in response_text:
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()

            data = json.loads(response_text)

            # Ensure we have the right number of results
            if len(data) != expected_count:
                raise ValueError(
                    f"Expected {expected_count} results, got {len(data)}"
                )

            return [
                ClassificationResult(
                    requires_response=bool(item["requires_response"]),
                    confidence=float(item["confidence"]),
                    reasoning=str(item["reasoning"]),
                )
                for item in data
            ]
        except Exception as e:
            # Fallback: return conservative classifications for all
            return [
                ClassificationResult(
                    requires_response=True,
                    confidence=0.5,
                    reasoning=f"Batch parsing failed: {e}. Classified as requiring response to be safe.",
                )
                for _ in range(expected_count)
            ]
