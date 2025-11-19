"""
Agent SDK classifier using Anthropic Agent SDK.

Uses Claude Code subscription via the Agent SDK for agentic email classification.
No API key required - uses your Claude Code subscription.
"""

import json
import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions
from app.services.classifiers.base import (
    EmailClassifier,
    ClassificationResult,
    EmailData,
)


class AgentSDKClassifier(EmailClassifier):
    """
    Email classifier using Anthropic Agent SDK.

    Features:
    - Uses Claude Code subscription (no API key needed)
    - Fast classification with Claude 4.5 Haiku
    - Structured decision-making
    """

    MODEL = "haiku"  # Claude 4.5 Haiku - fast and efficient for classification

    def __init__(self, api_key: str = ""):
        """
        Initialize Agent SDK classifier.

        Args:
            api_key: Not used for Agent SDK (uses Claude Code subscription)

        Note:
            This classifier uses your Claude Code subscription via the Agent SDK.
            No API key is required.
        """
        # Agent SDK uses Claude Code subscription, no API key needed
        pass

    def get_provider_name(self) -> str:
        """Get provider name."""
        return "agent_sdk"

    def _get_claude_cli_path(self) -> str:
        """
        Find the Claude CLI path.

        Searches common installation locations and returns the path.
        If not found, returns None and lets the SDK search in PATH.
        """
        import shutil
        import os

        # Try to find claude in PATH first
        cli_path = shutil.which("claude")
        if cli_path:
            return cli_path

        # Common installation paths
        common_paths = [
            "/opt/homebrew/bin/claude",  # Homebrew (ARM Mac)
            "/usr/local/bin/claude",     # Homebrew (Intel Mac) or manual install
            os.path.expanduser("~/node_modules/.bin/claude"),  # Local npm install
            os.path.expanduser("~/.npm-global/bin/claude"),    # Global npm install
        ]

        for path in common_paths:
            if os.path.isfile(path) and os.access(path, os.X_OK):
                return path

        # If not found, return None to let SDK search
        return None

    async def classify_email(self, email: EmailData) -> ClassificationResult:
        """
        Classify email using Agent SDK.

        Args:
            email: Email data to classify

        Returns:
            ClassificationResult with detailed reasoning
        """
        # Build classification prompt
        prompt = self._build_classification_prompt(email)

        # Find Claude CLI path
        cli_path = self._get_claude_cli_path()

        # Configure agent options
        # Using bypassPermissions since we run as non-root user and
        # classification doesn't need interactive approval
        options = ClaudeAgentOptions(
            system_prompt=self._get_system_prompt(),
            permission_mode='bypassPermissions',  # Auto-approve all actions
            model=self.MODEL,
            cli_path=cli_path
        )

        # Call Claude Agent SDK and collect assistant messages
        assistant_text = ""
        try:
            async for message in query(prompt=prompt, options=options):
                # Extract text from AssistantMessage only
                if hasattr(message, 'content') and message.content:
                    for block in message.content:
                        if hasattr(block, 'text'):
                            assistant_text += block.text
        except Exception as e:
            # Log detailed error for debugging
            import logging
            logger = logging.getLogger(__name__)
            error_details = str(e)
            logger.error(f"Agent SDK classification failed: {error_details}")

            # Check if CLI path was found
            if cli_path:
                logger.info(f"Claude CLI path used: {cli_path}")
            else:
                logger.warning("Claude CLI path not found - SDK will search PATH")

            # Fallback on error
            return ClassificationResult(
                requires_response=True,
                confidence=0.5,
                reasoning=f"Agent SDK error: {error_details}. Check stderr output for details. Classified as requiring response to be safe.",
                model_version=self.MODEL
            )

        # Parse response
        result = self._parse_agent_response(assistant_text)
        result.model_version = self.MODEL

        return result

    async def classify_emails_batch(
        self, emails: list[EmailData]
    ) -> list[ClassificationResult]:
        """
        Classify multiple emails using agentic batch processing.

        For agent approach, we process each email individually to maintain
        quality of analysis, but could be optimized for cost if needed.

        Args:
            emails: List of emails to classify

        Returns:
            List of ClassificationResults in same order as input
        """
        if not emails:
            return []

        # For agentic approach, process individually for higher quality
        # This ensures each email gets full tool-use analysis
        results = []
        for email in emails:
            result = await self.classify_email(email)
            results.append(result)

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

IMPORTANT: Respond ONLY with valid JSON in this exact format:
{
    "requires_response": true/false,
    "confidence": 0.0-1.0,
    "reasoning": "brief explanation"
}

Do not include any other text, markdown formatting, or explanations outside the JSON."""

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
{email.body[:2000]}

Respond with JSON only."""

    def _parse_agent_response(self, response_text: str) -> ClassificationResult:
        """Parse agent's response to extract classification."""
        try:
            # Clean up response text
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

            # Find JSON object in response
            if "{" in response_text and "}" in response_text:
                start = response_text.find("{")
                end = response_text.rfind("}") + 1
                json_str = response_text[start:end]
                data = json.loads(json_str)

                return ClassificationResult(
                    requires_response=bool(data.get("requires_response", True)),
                    confidence=float(data.get("confidence", 0.7)),
                    reasoning=str(data.get("reasoning", "Parsed from agent response")),
                )
        except Exception as e:
            # Fallback on parsing error
            pass

        # Conservative fallback
        return ClassificationResult(
            requires_response=True,
            confidence=0.5,
            reasoning=f"Failed to parse agent response. Classified as requiring response to be safe.",
        )
