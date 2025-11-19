"""Outlook service using MCP"""
from typing import List
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import httpx
from app.models import CalendarEvent, Email


class OutlookService:
    """Service for interacting with Outlook via Microsoft Graph API"""

    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://graph.microsoft.com/v1.0"
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

    async def get_todays_events(self) -> List[CalendarEvent]:
        """Get today's calendar events"""
        # Use UTC timezone for reliable Graph API queries
        today_start = datetime.now(ZoneInfo("UTC")).replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)

        # Format as ISO 8601 with 'Z' suffix for UTC (Graph API preferred format)
        params = {
            "$filter": f"start/dateTime ge '{today_start.strftime('%Y-%m-%dT%H:%M:%SZ')}' and start/dateTime lt '{today_end.strftime('%Y-%m-%dT%H:%M:%SZ')}'",
            "$orderby": "start/dateTime",
            "$select": "id,subject,start,end,location,organizer,isOnlineMeeting",
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/events", headers=self.headers, params=params
            )
            response.raise_for_status()
            data = response.json()

            events = []
            for event in data.get("value", []):
                # Parse start and end times with timezone
                start_tz = event["start"].get("timeZone", "UTC")
                end_tz = event["end"].get("timeZone", "UTC")

                start_dt = datetime.fromisoformat(event["start"]["dateTime"])
                end_dt = datetime.fromisoformat(event["end"]["dateTime"])

                # Add timezone info
                try:
                    start_dt = start_dt.replace(tzinfo=ZoneInfo(start_tz))
                    end_dt = end_dt.replace(tzinfo=ZoneInfo(end_tz))
                except Exception:
                    # Fallback to UTC if timezone is invalid
                    start_dt = start_dt.replace(tzinfo=ZoneInfo("UTC"))
                    end_dt = end_dt.replace(tzinfo=ZoneInfo("UTC"))

                events.append(
                    CalendarEvent(
                        id=event["id"],
                        subject=event["subject"],
                        start=start_dt,
                        end=end_dt,
                        location=event.get("location", {}).get("displayName"),
                        organizer=event.get("organizer", {})
                        .get("emailAddress", {})
                        .get("name"),
                        is_online_meeting=event.get("isOnlineMeeting", False),
                    )
                )

            return events

    async def get_upcoming_events(self, days: int = 7) -> List[CalendarEvent]:
        """Get upcoming calendar events"""
        # Use UTC timezone for reliable Graph API queries
        now = datetime.now(ZoneInfo("UTC"))
        future = now + timedelta(days=days)

        # Format as ISO 8601 with 'Z' suffix for UTC (Graph API preferred format)
        params = {
            "$filter": f"start/dateTime ge '{now.strftime('%Y-%m-%dT%H:%M:%SZ')}' and start/dateTime lt '{future.strftime('%Y-%m-%dT%H:%M:%SZ')}'",
            "$orderby": "start/dateTime",
            "$select": "id,subject,start,end,location,organizer,isOnlineMeeting",
            "$top": 50,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/events", headers=self.headers, params=params
            )
            response.raise_for_status()
            data = response.json()

            events = []
            for event in data.get("value", []):
                # Parse start and end times with timezone
                start_tz = event["start"].get("timeZone", "UTC")
                end_tz = event["end"].get("timeZone", "UTC")

                start_dt = datetime.fromisoformat(event["start"]["dateTime"])
                end_dt = datetime.fromisoformat(event["end"]["dateTime"])

                # Add timezone info
                try:
                    start_dt = start_dt.replace(tzinfo=ZoneInfo(start_tz))
                    end_dt = end_dt.replace(tzinfo=ZoneInfo(end_tz))
                except Exception:
                    # Fallback to UTC if timezone is invalid
                    start_dt = start_dt.replace(tzinfo=ZoneInfo("UTC"))
                    end_dt = end_dt.replace(tzinfo=ZoneInfo("UTC"))

                events.append(
                    CalendarEvent(
                        id=event["id"],
                        subject=event["subject"],
                        start=start_dt,
                        end=end_dt,
                        location=event.get("location", {}).get("displayName"),
                        organizer=event.get("organizer", {})
                        .get("emailAddress", {})
                        .get("name"),
                        is_online_meeting=event.get("isOnlineMeeting", False),
                    )
                )

            return events

    async def get_emails_requiring_response(self) -> List[Email]:
        """Get emails that require a response (unread, not sent by me, recent)"""
        params = {
            "$filter": "isRead eq false and isDraft eq false",
            "$orderby": "receivedDateTime desc",
            "$select": "id,subject,from,receivedDateTime,bodyPreview,isRead,hasAttachments,importance",
            "$top": 20,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/mailFolders/inbox/messages",
                headers=self.headers,
                params=params,
            )
            response.raise_for_status()
            data = response.json()

            emails = []
            for email in data.get("value", []):
                # Filter out automated emails and newsletters (basic heuristic)
                subject = email.get("subject", "").lower()
                if any(
                    word in subject
                    for word in ["newsletter", "notification", "automated", "no-reply"]
                ):
                    continue

                emails.append(
                    Email(
                        id=email["id"],
                        subject=email["subject"],
                        from_email=email["from"]["emailAddress"]["address"],
                        from_name=email["from"]["emailAddress"]["name"],
                        received_time=datetime.fromisoformat(
                            email["receivedDateTime"].replace("Z", "+00:00")
                        ),
                        preview=email.get("bodyPreview", "")[:200],
                        is_read=email["isRead"],
                        has_attachments=email.get("hasAttachments", False),
                        importance=email.get("importance", "normal"),
                    )
                )

            return emails

    async def get_unread_emails(self) -> List[Email]:
        """Get all unread emails"""
        params = {
            "$filter": "isRead eq false",
            "$orderby": "receivedDateTime desc",
            "$select": "id,subject,from,receivedDateTime,bodyPreview,isRead,hasAttachments,importance",
            "$top": 50,
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/mailFolders/inbox/messages",
                headers=self.headers,
                params=params,
            )
            response.raise_for_status()
            data = response.json()

            emails = []
            for email in data.get("value", []):
                emails.append(
                    Email(
                        id=email["id"],
                        subject=email["subject"],
                        from_email=email["from"]["emailAddress"]["address"],
                        from_name=email["from"]["emailAddress"]["name"],
                        received_time=datetime.fromisoformat(
                            email["receivedDateTime"].replace("Z", "+00:00")
                        ),
                        preview=email.get("bodyPreview", "")[:200],
                        is_read=email["isRead"],
                        has_attachments=email.get("hasAttachments", False),
                        importance=email.get("importance", "normal"),
                    )
                )

            return emails

    async def get_email_with_body(self, email_id: str) -> dict:
        """
        Get single email with full body content.

        Args:
            email_id: Microsoft Graph email ID

        Returns:
            Email data dictionary with full body content
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me/messages/{email_id}",
                headers=self.headers,
                params={
                    "$select": "id,subject,from,toRecipients,ccRecipients,receivedDateTime,body,bodyPreview,isRead,hasAttachments,importance"
                },
            )
            response.raise_for_status()
            return response.json()

    async def batch_get_emails_with_body(self, email_ids: list[str]) -> dict[str, dict]:
        """
        Get multiple emails with full body content efficiently.

        Args:
            email_ids: List of Microsoft Graph email IDs

        Returns:
            Dictionary mapping email_id to email data
        """
        if not email_ids:
            return {}

        # Microsoft Graph supports batch requests, but for simplicity
        # we'll fetch individually (could optimize with $batch endpoint)
        results = {}
        async with httpx.AsyncClient() as client:
            for email_id in email_ids:
                try:
                    response = await client.get(
                        f"{self.base_url}/me/messages/{email_id}",
                        headers=self.headers,
                        params={
                            "$select": "id,subject,from,toRecipients,ccRecipients,receivedDateTime,body,bodyPreview,isRead,hasAttachments,importance"
                        },
                    )
                    response.raise_for_status()
                    results[email_id] = response.json()
                except Exception as e:
                    # Skip emails that fail to fetch
                    print(f"Warning: Failed to fetch email {email_id}: {e}")
                    continue

        return results

    async def get_user_info(self) -> dict:
        """
        Get the current user's information.

        Returns:
            Dict with keys:
                - displayName: str
                - mail: str (email address)
                - id: str (user ID)
        """
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/me",
                headers=self.headers,
            )
            response.raise_for_status()
            return response.json()

    async def get_user_display_name(self) -> str:
        """
        Get the current user's display name.

        Returns:
            User's display name (e.g., "John Doe")
        """
        user_info = await self.get_user_info()
        return user_info.get("displayName", "")
