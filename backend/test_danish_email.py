"""
Quick test script to debug Danish email classification using Agent SDK.
"""

import asyncio
import os
from app.services.classifiers.agent_sdk_classifier import AgentSDKClassifier
from app.services.classifiers.base import EmailData


async def test_danish_email():
    """Test the specific Danish email that's not classifying correctly."""

    print("Testing with Agent SDK (using Claude Code subscription)...\n")

    # Create the email data
    email_body = """Hej Martin,

Har brug for din hjælp til en opgave med at få excel til at sortere alfabetisk.

​
​Kind regards,
​​​​
Martin Hatting Petersen
MSc Eng. Machine learning
Senior Data Scientist
Billede
Kuatro Group ApS ǀ Nannasgade 28 ǀ DK-2200 Copenhagen N ǀ +45 98999888 ǀ Website ǀ Linkedin

‑‑‑
This email (including any attachments) is intended solely for the designated recipient(s) and may contain confidential information protected by law.
 Be advised that any unauthorized reading, disclosure, copying, or distribution of this email or use of the information contained herein is strictly prohibited and may infringe upon proprietary rights.
 If you are not the intended recipient, kindly return this email to the sender and promptly delete it from your system."""

    email_data = EmailData(
        email_id="test-danish-1",
        subject="Excel sorting help",
        body=email_body,
        from_email="martin@kuatro.dk",
        from_name="Martin Hatting Petersen",
        to_recipients=["martin@example.com"],  # Assuming this is sent to user
        cc_recipients=[],
        received_time="2025-01-16T10:00:00Z",
        importance="normal",
        has_attachments=False
    )

    # Create classifier and classify
    print("Testing Danish email classification...\n")
    print(f"Subject: {email_data.subject}")
    print(f"From: {email_data.from_name} <{email_data.from_email}>")
    print(f"Body preview: {email_data.body[:100]}...\n")

    classifier = AgentSDKClassifier()
    print("Calling Agent SDK classifier (this will use Claude Code)...\n")
    result = await classifier.classify_email(email_data)

    print("CLASSIFICATION RESULT:")
    print(f"  Requires Response: {result.requires_response}")
    print(f"  Confidence: {result.confidence}")
    print(f"  Reasoning: {result.reasoning}")
    print(f"  Model: {result.model_version}")

    # Expected result: should be True
    if result.requires_response:
        print("\n✅ PASS: Email correctly classified as requiring response")
    else:
        print("\n❌ FAIL: Email should require response (it asks for help)")
        print("   Danish text 'Har brug for din hjælp' = 'Need your help'")


if __name__ == "__main__":
    asyncio.run(test_danish_email())
