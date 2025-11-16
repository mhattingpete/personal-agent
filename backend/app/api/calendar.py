"""Calendar endpoints"""
from fastapi import APIRouter, Header, HTTPException
from typing import List

from app.models import CalendarEvent
from app.services.outlook import OutlookService

router = APIRouter()


@router.get("/events/today", response_model=List[CalendarEvent])
async def get_todays_events(authorization: str = Header(...)):
    """Get today's calendar events"""
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get Outlook service
        outlook = OutlookService(token)

        # Get events
        events = await outlook.get_todays_events()

        return events
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/events/upcoming", response_model=List[CalendarEvent])
async def get_upcoming_events(authorization: str = Header(...), days: int = 7):
    """Get upcoming calendar events"""
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get Outlook service
        outlook = OutlookService(token)

        # Get events
        events = await outlook.get_upcoming_events(days)

        return events
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
