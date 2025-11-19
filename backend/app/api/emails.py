"""Email endpoints"""
from fastapi import APIRouter, Header, HTTPException, Depends
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Email
from app.services.outlook import OutlookService
from app.services.email_classification_service import EmailClassificationService
from app.repositories.classification_repo import ClassificationRepository
from app.database import get_db

router = APIRouter()


@router.get("/requires-response", response_model=List[Email])
async def get_emails_requiring_response(
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Get emails that require a response using AI classification.

    Uses intelligent AI classification (Claude Agent SDK or API) to determine
    which emails require user action, considering context, sender, recipients,
    and content. Results are cached for 7 days to minimize API costs.
    """
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get Outlook service
        outlook = OutlookService(token)

        # Get classification service
        classification_service = EmailClassificationService(outlook, db)

        # Get emails requiring response (AI-powered)
        emails = await classification_service.get_emails_requiring_response()

        return emails
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/unread", response_model=List[Email])
async def get_unread_emails(authorization: str = Header(...)):
    """Get unread emails"""
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get Outlook service
        outlook = OutlookService(token)

        # Get emails
        emails = await outlook.get_unread_emails()

        return emails
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{email_id}/classification")
async def delete_email_classification(
    email_id: str,
    authorization: str = Header(...),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete cached classification for an email.

    This forces the email to be reclassified on next request.
    Useful for retrying classification with updated settings or after errors.
    """
    try:
        # Create repo
        repo = ClassificationRepository(db)

        # Delete classification
        deleted = await repo.delete_classification(email_id)

        if deleted:
            return {"success": True, "message": "Classification cache deleted"}
        else:
            return {
                "success": False,
                "message": "No cached classification found for this email",
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
