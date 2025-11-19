"""Shared data models"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class CalendarEvent(BaseModel):
    """Calendar event model"""

    id: str
    subject: str
    start: datetime
    end: datetime
    location: Optional[str] = None
    organizer: Optional[str] = None
    is_online_meeting: bool = False


class Email(BaseModel):
    """Email model"""

    id: str
    subject: str
    from_email: str
    from_name: str
    received_time: datetime
    preview: str
    is_read: bool
    has_attachments: bool
    importance: str
    body: Optional[str] = None  # Full email body (HTML or text)
    ai_classification: Optional[dict] = None  # AI classification metadata
