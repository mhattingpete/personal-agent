"""Email endpoints"""
from fastapi import APIRouter, Header, HTTPException
from typing import List

from app.models import Email
from app.services.outlook import OutlookService

router = APIRouter()


@router.get("/requires-response", response_model=List[Email])
async def get_emails_requiring_response(authorization: str = Header(...)):
    """Get emails that require a response"""
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get Outlook service
        outlook = OutlookService(token)

        # Get emails
        emails = await outlook.get_emails_requiring_response()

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
