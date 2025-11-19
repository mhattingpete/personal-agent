"""
Email classification service.

Orchestrates AI-powered email classification with caching.
"""

from typing import List
from datetime import datetime, timedelta
from app.models import Email
from app.services.outlook import OutlookService
from app.services.classifiers.base import EmailData, ClassificationResult
from app.services.classifiers.factory import get_classifier
from app.repositories.classification_repo import ClassificationRepository
from app.config import settings
from sqlalchemy.ext.asyncio import AsyncSession


class EmailClassificationService:
    """Service for AI-powered email classification."""

    def __init__(self, outlook_service: OutlookService, db_session: AsyncSession):
        """
        Initialize classification service.

        Args:
            outlook_service: Outlook service for fetching emails
            db_session: Database session for classification cache
        """
        self.outlook = outlook_service
        self.repo = ClassificationRepository(db_session)

        # Try to initialize classifier, but handle case where it's not configured
        try:
            self.classifier = get_classifier(settings)
            self.classifier_available = True
        except ValueError as e:
            # Classifier not configured (missing API key)
            self.classifier = None
            self.classifier_available = False
            self.classifier_error = str(e)

    async def get_emails_requiring_response(self) -> List[Email]:
        """
        Get emails that require a response using AI classification.

        This replaces the old keyword-based filtering with intelligent AI classification
        that considers context, sender, recipients, and content.

        Returns:
            List of emails that require response, sorted by confidence (descending)
        """
        # Check if classifier is available
        if not self.classifier_available:
            # Return empty list if classifier is not configured
            # User needs to configure ANTHROPIC_API_KEY in setup
            return []

        # Step 1: Fetch candidate emails (unread + last 7 days)
        candidate_emails = await self._fetch_candidate_emails()

        if not candidate_emails:
            return []

        # Step 2: Check classification cache
        email_ids = [email.id for email in candidate_emails]
        cached_classifications = await self.repo.batch_get_classifications(email_ids)

        # Step 3: Identify emails needing classification
        uncached_email_ids = [
            email_id
            for email_id in email_ids
            if email_id not in cached_classifications
        ]

        # Step 4: Classify uncached emails
        if uncached_email_ids:
            await self._classify_and_cache_emails(
                uncached_email_ids, candidate_emails
            )
            # Refresh cache after classification
            cached_classifications = await self.repo.batch_get_classifications(
                email_ids
            )

        # Step 5: Filter emails requiring response and attach classification metadata
        emails_requiring_response = []
        for email in candidate_emails:
            classification = cached_classifications.get(email.id)
            if classification and classification.requires_response:
                # Attach AI classification metadata
                email.ai_classification = {
                    "requires_response": classification.requires_response,
                    "confidence": classification.confidence,
                    "reasoning": classification.reasoning,
                    "provider": self.classifier.get_provider_name(),
                    "model_version": classification.model_version,
                }
                emails_requiring_response.append(email)

        # Step 6: Sort by confidence (highest first)
        emails_requiring_response.sort(
            key=lambda e: e.ai_classification.get("confidence", 0), reverse=True
        )

        return emails_requiring_response

    async def _fetch_candidate_emails(self) -> List[Email]:
        """
        Fetch candidate emails for classification.

        Includes:
        - All unread emails
        - Emails from last 7 days that haven't been responded to

        Returns:
            List of Email objects (without body to save bandwidth)
        """
        # For now, fetch unread emails as primary candidates
        # TODO: Add logic to fetch emails from last 7 days that haven't been responded to
        return await self.outlook.get_unread_emails()

    async def _classify_and_cache_emails(
        self, email_ids: List[str], all_emails: List[Email]
    ) -> None:
        """
        Fetch full bodies, classify emails, and save to cache.

        Args:
            email_ids: IDs of emails to classify
            all_emails: All candidate emails (to find matching ones)
        """
        # Fetch full email bodies
        emails_with_body = await self.outlook.batch_get_emails_with_body(email_ids)

        # Build EmailData objects for classification
        email_data_list = []
        email_data_map = {}  # Map email_id to EmailData for later lookup

        for email_id, email_dict in emails_with_body.items():
            # Find corresponding Email object for metadata
            email_obj = next((e for e in all_emails if e.id == email_id), None)
            if not email_obj:
                continue

            # Extract body content
            body_content = ""
            if "body" in email_dict and "content" in email_dict["body"]:
                body_content = email_dict["body"]["content"]

            # Extract recipients
            to_recipients = [
                recipient["emailAddress"]["address"]
                for recipient in email_dict.get("toRecipients", [])
            ]
            cc_recipients = [
                recipient["emailAddress"]["address"]
                for recipient in email_dict.get("ccRecipients", [])
            ]

            email_data = EmailData(
                email_id=email_id,
                subject=email_obj.subject,
                body=body_content,
                from_email=email_obj.from_email,
                from_name=email_obj.from_name,
                to_recipients=to_recipients,
                cc_recipients=cc_recipients,
                received_time=email_obj.received_time.isoformat(),
                importance=email_obj.importance,
                has_attachments=email_obj.has_attachments,
            )

            email_data_list.append(email_data)
            email_data_map[email_id] = email_data

        if not email_data_list:
            return

        # Classify emails in batch
        classifications = await self.classifier.classify_emails_batch(email_data_list)

        # Save classifications to cache
        provider = self.classifier.get_provider_name()
        classifications_to_save = {}

        for email_data, classification in zip(email_data_list, classifications):
            classifications_to_save[email_data.email_id] = (classification, provider)

        await self.repo.batch_save_classifications(classifications_to_save)
