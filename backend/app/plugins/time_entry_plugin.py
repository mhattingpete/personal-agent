"""Time entry plugin for auto-suggesting time entries based on calendar and Excel allocations"""

from typing import Any, Dict
from datetime import datetime
from app.plugins import Plugin
from app.services.outlook import OutlookService
from app.services.sharepoint_service import SharePointService
from app.services.time_entry_calculation import TimeEntryCalculationService
from app.repositories.time_entry_repo import TimeEntryRepository
from app.database import AsyncSessionLocal
import json
from pathlib import Path


class TimeEntryPlugin(Plugin):
    """Plugin for generating time entry suggestions"""

    @property
    def name(self) -> str:
        return "time-entry-suggestions"

    @property
    def description(self) -> str:
        return "Auto-suggests time entries based on calendar events and weekly Excel plan"

    @property
    def version(self) -> str:
        return "0.1.0"

    async def initialize(self) -> None:
        """Initialize the plugin"""
        # No initialization needed
        pass

    async def get_widget_data(self, access_token: str, force_refresh: bool = False) -> Dict[str, Any]:
        """
        Get time entry suggestions for today.

        Args:
            access_token: Microsoft Graph API access token
            force_refresh: If True, bypass cache and fetch fresh data

        Returns:
            Dict with keys:
                - suggestions: List of suggestion dicts
                - summary: Summary dict with hours breakdown
                - date: Date for suggestions
                - last_updated: ISO timestamp
                - error: Optional error message if something went wrong
        """
        try:
            # Get today's date
            today = datetime.now().strftime("%Y-%m-%d")

            # Initialize services
            outlook_service = OutlookService(access_token)
            sharepoint_service = SharePointService(access_token)
            calculation_service = TimeEntryCalculationService()

            # Get database session
            async with AsyncSessionLocal() as db_session:
                repo = TimeEntryRepository(db_session)

                # Check cache first (unless force_refresh is True)
                cached_suggestions = None
                if not force_refresh:
                    cached_suggestions = await repo.get_suggestions_for_date(today)

                if cached_suggestions and not force_refresh:
                    # Use cached data
                    suggestions = [
                        {
                            "project_name": s.project_name,
                            "suggested_hours": s.suggested_hours,
                            "meeting_hours": s.meeting_hours,
                            "allocation_percent": s.allocation_percent,
                        }
                        for s in cached_suggestions
                    ]

                    # Calculate summary from cached data
                    total_meeting_hours = cached_suggestions[0].meeting_hours if cached_suggestions else 0
                    available_hours = max(0, 7.4 - total_meeting_hours)

                    return {
                        "suggestions": suggestions,
                        "summary": {
                            "total_work_hours": 7.4,
                            "meeting_hours": total_meeting_hours,
                            "available_hours": available_hours,
                        },
                        "date": today,
                        "last_updated": cached_suggestions[0].calculated_at.isoformat() if cached_suggestions else None,
                        "cached": True,
                    }

                # No cache, calculate fresh
                # Get today's calendar events
                calendar_events = await outlook_service.get_todays_events()

                # Get current user's display name for filtering allocations
                user_display_name = await outlook_service.get_user_display_name()
                print(f"[TimeEntry] Current user display name: {user_display_name}")

                # Get Excel project allocations
                # Load config from file
                config_file = Path.home() / ".personal-agent" / "config.json"
                sharepoint_url = None
                local_file = None

                if config_file.exists():
                    try:
                        with open(config_file, "r") as f:
                            config = json.load(f)
                            sharepoint_url = config.get("sharepoint_file_url")
                            local_file = config.get("local_excel_file")
                    except Exception:
                        pass

                # For initial testing, support local file from Documents folder
                if not sharepoint_url and not local_file:
                    # Use the test file in Documents folder
                    local_file = str(Path.home() / "Documents" / "Innovation Weekly lookahaed.xlsx")

                try:
                    print(f"[TimeEntry] Fetching Excel data - SharePoint URL: {sharepoint_url}, Local: {local_file}")
                    df = await sharepoint_service.get_weekly_lookahead_data(
                        sharepoint_url=sharepoint_url,
                        local_file_path=local_file,
                    )
                    print(f"[TimeEntry] Excel loaded - Shape: {df.shape}, Columns: {df.columns[:10]}")

                    # Extract project allocations for the current user ONLY
                    project_allocations = sharepoint_service.extract_project_allocations(
                        df, today, person_name=user_display_name
                    )
                    print(f"[TimeEntry] Extracted allocations for {today} (user: {user_display_name}): {project_allocations}")

                    # If no allocations found, use placeholder
                    if not project_allocations:
                        print(f"[TimeEntry] No allocations found, using fallback")
                        project_allocations = [
                            {"project_name": "General Work", "allocation_percent": 1.0}
                        ]

                except Exception as excel_error:
                    # If Excel parsing fails, use placeholder allocation
                    import traceback
                    print(f"[TimeEntry] Excel parsing error: {excel_error}")
                    print(traceback.format_exc())
                    project_allocations = [
                        {"project_name": "General Work", "allocation_percent": 1.0}
                    ]

                # Generate suggestions
                result = calculation_service.generate_suggestions_for_date(
                    calendar_events, project_allocations
                )

                # Save to cache
                await repo.save_suggestions(
                    date=today,
                    suggestions=result["suggestions"],
                    excel_file_path=sharepoint_url or local_file,
                )

                return {
                    **result,
                    "date": today,
                    "last_updated": datetime.utcnow().isoformat(),
                    "cached": False,
                }

        except Exception as e:
            # Return error state
            return {
                "suggestions": [],
                "summary": {
                    "total_work_hours": 7.4,
                    "meeting_hours": 0,
                    "available_hours": 7.4,
                },
                "date": datetime.now().strftime("%Y-%m-%d"),
                "last_updated": datetime.utcnow().isoformat(),
                "error": str(e),
            }
