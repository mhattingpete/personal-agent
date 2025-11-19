#!/usr/bin/env python3
"""Test Agent SDK classification directly."""

import asyncio
from app.services.classifiers.agent_sdk_classifier import AgentSDKClassifier
from app.services.classifiers.base import EmailData


async def test_classification():
    """Test classifying a simple email."""

    # Create classifier
    classifier = AgentSDKClassifier()

    # Test email (Danish)
    from datetime import datetime
    email = EmailData(
        email_id="test-123",
        subject="Hjælp til opgave",
        from_email="martin@example.com",
        from_name="Martin Hatting Petersen",
        body="Hej Martin, Har brug for din hjælp til en opgave med at få excel til at sortere alfabetisk. Kind regards, Martin",
        to_recipients=["you@example.com"],
        cc_recipients=[],
        importance="normal",
        has_attachments=False,
        received_time=datetime.now().isoformat()
    )

    print("Testing email classification...")
    print(f"Subject: {email.subject}")
    print(f"From: {email.from_name}")
    print(f"Body preview: {email.body[:100]}...")
    print()

    try:
        result = await classifier.classify_email(email)

        print("✅ Classification successful!")
        print(f"Requires response: {result.requires_response}")
        print(f"Confidence: {result.confidence:.2%}")
        print(f"Reasoning: {result.reasoning}")
        print(f"Model: {result.model_version}")

        return result.requires_response

    except Exception as e:
        print(f"❌ Classification failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    result = asyncio.run(test_classification())
    exit(0 if result else 1)
