"""Time entry calculation service for generating suggestions based on calendar and Excel data"""

from typing import List
from datetime import datetime, timedelta
from app.models import CalendarEvent


class TimeEntryCalculationService:
    """Service for calculating time entry suggestions"""

    STANDARD_WORK_HOURS = 7.4  # Standard work day in hours

    def __init__(self):
        pass

    def filter_meetings(self, events: List[CalendarEvent]) -> List[CalendarEvent]:
        """
        Filter out meetings that should not count towards time allocation.

        Excludes:
        - Meetings with "stand" or "standup" in subject (case-insensitive)
        - Meetings 15 minutes or shorter

        Args:
            events: List of calendar events

        Returns:
            Filtered list of events that should be counted
        """
        filtered = []

        for event in events:
            # Calculate duration in minutes
            duration_minutes = (event.end - event.start).total_seconds() / 60

            # Check if it's a stand-up
            subject_lower = event.subject.lower()
            is_standup = "stand" in subject_lower or "standup" in subject_lower

            # Exclude if it's a stand-up or ≤15 minutes
            if is_standup or duration_minutes <= 15:
                continue

            filtered.append(event)

        return filtered

    def calculate_meeting_hours(self, events: List[CalendarEvent]) -> float:
        """
        Calculate total meeting hours from calendar events.

        Args:
            events: List of calendar events (should be pre-filtered)

        Returns:
            Total hours as float
        """
        total_seconds = 0

        for event in events:
            duration = event.end - event.start
            total_seconds += duration.total_seconds()

        return total_seconds / 3600  # Convert to hours

    def calculate_suggestions(
        self,
        meeting_hours: float,
        project_allocations: List[dict],
    ) -> List[dict]:
        """
        Calculate time entry suggestions based on meeting hours and project allocations.

        Formula:
        available_time = 7.4h - meeting_hours
        For each project:
            suggested_hours = available_time * allocation_percent

        Args:
            meeting_hours: Total meeting hours for the day
            project_allocations: List of dicts with keys:
                - project_name: str
                - allocation_percent: float (0.0 to 1.0)

        Returns:
            List of dicts with keys:
                - project_name: str
                - suggested_hours: float
                - meeting_hours: float (same for all)
                - allocation_percent: float
        """
        available_time = max(0, self.STANDARD_WORK_HOURS - meeting_hours)

        suggestions = []
        for allocation in project_allocations:
            suggested_hours = available_time * allocation["allocation_percent"]

            suggestions.append({
                "project_name": allocation["project_name"],
                "suggested_hours": round(suggested_hours, 2),
                "meeting_hours": round(meeting_hours, 2),
                "allocation_percent": allocation["allocation_percent"],
            })

        return suggestions

    def generate_suggestions_for_date(
        self,
        calendar_events: List[CalendarEvent],
        project_allocations: List[dict],
    ) -> dict:
        """
        Generate complete time entry suggestions for a date.

        Args:
            calendar_events: All calendar events for the day
            project_allocations: Project allocations from Excel

        Returns:
            Dict with keys:
                - suggestions: List of suggestion dicts
                - summary: Dict with:
                    - total_work_hours: float (7.4)
                    - meeting_hours: float
                    - available_hours: float
                    - filtered_meeting_count: int
                    - excluded_meeting_count: int
        """
        # Filter meetings
        filtered_events = self.filter_meetings(calendar_events)
        excluded_count = len(calendar_events) - len(filtered_events)

        # Calculate meeting hours
        meeting_hours = self.calculate_meeting_hours(filtered_events)

        # Generate suggestions
        suggestions = self.calculate_suggestions(meeting_hours, project_allocations)

        # Calculate summary
        available_hours = max(0, self.STANDARD_WORK_HOURS - meeting_hours)

        return {
            "suggestions": suggestions,
            "summary": {
                "total_work_hours": self.STANDARD_WORK_HOURS,
                "meeting_hours": round(meeting_hours, 2),
                "available_hours": round(available_hours, 2),
                "filtered_meeting_count": len(filtered_events),
                "excluded_meeting_count": excluded_count,
                "total_meeting_count": len(calendar_events),
            },
        }

    def format_for_export(self, suggestions: List[dict], date: str) -> dict:
        """
        Format suggestions for Excel export.

        Args:
            suggestions: List of suggestion dicts
            date: Date in YYYY-MM-DD format

        Returns:
            Dict with export-ready data structure
        """
        export_data = {
            "date": date,
            "entries": [],
        }

        for suggestion in suggestions:
            export_data["entries"].append({
                "Date": date,
                "Project": suggestion["project_name"],
                "Hours": suggestion["suggested_hours"],
                "Notes": f"Auto-suggested (meetings: {suggestion['meeting_hours']}h)",
            })

        return export_data
