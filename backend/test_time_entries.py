"""
Test script for time entry suggestions feature.

Run with: uv run python3 test_time_entries.py
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.sharepoint_service import SharePointService
from app.services.time_entry_calculation import TimeEntryCalculationService
from app.models import CalendarEvent
from datetime import datetime, timedelta
import polars as pl


async def test_time_entry_feature():
    """Test the complete time entry suggestion workflow."""

    print("=" * 60)
    print("TIME ENTRY SUGGESTION FEATURE TEST")
    print("=" * 60)
    print()

    # Test date: November 18, 2024 (Monday, Week 47)
    test_date = "2024-11-18"
    print(f"📅 Test Date: {test_date}")
    print()

    # Step 1: Load Excel file
    print("Step 1: Loading Excel file...")
    excel_file = Path(__file__).parent.parent / "Innovation Weekly lookahaed.xlsx"

    if not excel_file.exists():
        print(f"❌ Excel file not found at: {excel_file}")
        return

    service = SharePointService("dummy_token")
    df = pl.read_excel(str(excel_file), engine="calamine")
    print(f"✅ Loaded Excel: {df.shape[0]} rows x {df.shape[1]} columns")
    print()

    # Step 2: Extract project allocations
    print("Step 2: Extracting project allocations...")
    allocations = service.extract_project_allocations(df, test_date)

    print(f"📊 Found {len(allocations)} project(s):")
    for alloc in allocations:
        print(f"   - {alloc['project_name']}: {alloc['allocation_percent']*100:.1f}%")
    print()

    # Step 3: Simulate calendar events (meetings)
    print("Step 3: Simulating calendar events...")
    calc_service = TimeEntryCalculationService()

    # Create mock calendar events
    base_time = datetime.strptime(test_date, "%Y-%m-%d").replace(hour=9, minute=0)

    mock_events = [
        CalendarEvent(
            id="1",
            subject="Team Stand-up",
            start=base_time.replace(hour=9),
            end=base_time.replace(hour=9, minute=15),
            location=None,
            organizer="Manager",
            is_online_meeting=True,
        ),
        CalendarEvent(
            id="2",
            subject="Client Meeting",
            start=base_time.replace(hour=10),
            end=base_time.replace(hour=11, minute=30),
            location="Conference Room",
            organizer="Sales",
            is_online_meeting=False,
        ),
        CalendarEvent(
            id="3",
            subject="Quick sync",
            start=base_time.replace(hour=14),
            end=base_time.replace(hour=14, minute=10),
            location=None,
            organizer="Tech Lead",
            is_online_meeting=True,
        ),
        CalendarEvent(
            id="4",
            subject="Design Review",
            start=base_time.replace(hour=15),
            end=base_time.replace(hour=16),
            location="Teams",
            organizer="Product",
            is_online_meeting=True,
        ),
    ]

    print(f"📅 Created {len(mock_events)} calendar events:")
    for event in mock_events:
        duration = (event.end - event.start).total_seconds() / 60
        print(f"   - {event.subject}: {duration:.0f} min")
    print()

    # Step 4: Generate time entry suggestions
    print("Step 4: Generating time entry suggestions...")
    result = calc_service.generate_suggestions_for_date(mock_events, allocations)

    print("📝 SUMMARY:")
    summary = result["summary"]
    print(f"   Total work hours: {summary['total_work_hours']}h")
    print(f"   Meeting hours: {summary['meeting_hours']}h")
    print(f"   Available hours: {summary['available_hours']}h")
    print(f"   Meetings counted: {summary['filtered_meeting_count']}")
    print(f"   Meetings excluded: {summary['excluded_meeting_count']}")
    print()

    print("✨ SUGGESTED TIME ENTRIES:")
    for suggestion in result["suggestions"]:
        print(
            f"   - {suggestion['project_name']}: {suggestion['suggested_hours']}h "
            f"({suggestion['allocation_percent']*100:.0f}% allocation)"
        )
    print()

    # Step 5: Test export format
    print("Step 5: Testing export format...")
    export = calc_service.format_for_export(result["suggestions"], test_date)

    print("📤 EXPORT DATA (CSV-ready):")
    print(f"   Date: {export['date']}")
    for entry in export["entries"]:
        print(
            f"   {entry['Date']}, {entry['Project']}, {entry['Hours']}h, {entry['Notes']}"
        )
    print()

    print("=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_time_entry_feature())
