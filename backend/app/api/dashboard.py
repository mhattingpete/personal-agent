"""Dashboard endpoints"""
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from typing import List
from datetime import datetime

from app.services.outlook import OutlookService

router = APIRouter()


class DashboardSummary(BaseModel):
    """Dashboard summary model"""

    greeting: str
    date: str
    events_count: int
    emails_count: int
    tasks_count: int


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(authorization: str = Header(...)):
    """Get dashboard summary"""
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get Outlook service
        outlook = OutlookService(token)

        # Get counts
        events = await outlook.get_todays_events()
        emails = await outlook.get_emails_requiring_response()

        # Determine greeting based on time
        hour = datetime.now().hour
        if hour < 12:
            greeting = "Good morning"
        elif hour < 18:
            greeting = "Good afternoon"
        else:
            greeting = "Good evening"

        return DashboardSummary(
            greeting=greeting,
            date=datetime.now().strftime("%A, %B %d, %Y"),
            events_count=len(events),
            emails_count=len(emails),
            tasks_count=0,  # TODO: Implement tasks
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
