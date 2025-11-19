"""
Classifier factory for instantiating the correct email classifier based on configuration.

This factory implements the Strategy pattern, allowing the application to switch
between different classification providers without changing calling code.
"""

from app.config import Settings
from app.services.classifiers.base import EmailClassifier
from app.services.classifiers.agent_sdk_classifier import AgentSDKClassifier
from app.services.classifiers.api_classifier import APIClassifier


def get_classifier(config: Settings) -> EmailClassifier:
    """
    Get email classifier instance based on configuration.

    Args:
        config: Application settings containing classification configuration

    Returns:
        EmailClassifier instance (either AgentSDKClassifier or APIClassifier)

    Raises:
        ValueError: If provider is unknown or required configuration is missing
    """
    provider = config.classification_provider.lower()

    if provider == "agent_sdk":
        # Agent SDK classifier
        # Uses Claude Code subscription via Agent SDK
        # No API key required - uses your Claude Code subscription
        return AgentSDKClassifier()

    elif provider == "api":
        # Direct API classifier
        # Requires user's Anthropic API key
        api_key = config.anthropic_api_key

        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY is required when classification_provider is 'api'. "
                "Please set it in your configuration (web UI or .env file)."
            )

        return APIClassifier(api_key=api_key)

    else:
        raise ValueError(
            f"Unknown classification provider: '{provider}'. "
            f"Expected 'agent_sdk' or 'api'."
        )


def get_classifier_info(config: Settings) -> dict:
    """
    Get information about the current classifier configuration.

    Useful for displaying status in UI or debugging.

    Args:
        config: Application settings

    Returns:
        Dictionary with provider name, status, and configuration details
    """
    provider = config.classification_provider.lower()
    has_api_key = bool(config.anthropic_api_key)

    info = {
        "provider": provider,
        "configured": False,
        "ready": False,
        "message": "",
    }

    if provider == "agent_sdk":
        info["configured"] = True
        info["ready"] = True  # Always ready - uses Claude Code subscription
        info["message"] = "Agent SDK with Claude Code subscription (no API key required)"

    elif provider == "api":
        info["configured"] = has_api_key
        info["ready"] = has_api_key
        info["message"] = (
            "Direct API classifier ready"
            if has_api_key
            else "Direct API requires ANTHROPIC_API_KEY"
        )

    else:
        info["message"] = f"Unknown provider: {provider}"

    return info
