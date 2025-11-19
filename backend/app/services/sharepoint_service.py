"""SharePoint service for fetching and parsing Excel files via Microsoft Graph API"""

from typing import Optional
from io import BytesIO
import httpx
import polars as pl


class SharePointService:
    """Service for interacting with SharePoint via Microsoft Graph API"""

    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://graph.microsoft.com/v1.0"
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

    async def get_excel_file(
        self, site_id: str, drive_id: str, file_path: str
    ) -> bytes:
        """
        Fetch Excel file bytes from SharePoint.

        Args:
            site_id: SharePoint site ID
            drive_id: Document library drive ID
            file_path: File path within the drive (e.g., "/Innovation Weekly lookahaed.xlsx")

        Returns:
            Excel file bytes

        Raises:
            httpx.HTTPStatusError: If file not found or access denied
        """
        # Construct Microsoft Graph API URL for file download
        # URL format: /sites/{site-id}/drives/{drive-id}/root:{file-path}:/content
        url = f"{self.base_url}/sites/{site_id}/drives/{drive_id}/root:{file_path}:/content"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.content

    async def get_excel_file_by_url(self, sharepoint_url: str) -> bytes:
        """
        Fetch Excel file bytes from SharePoint using direct URL.

        Args:
            sharepoint_url: Full SharePoint URL to the file

        Returns:
            Excel file bytes

        Raises:
            httpx.HTTPStatusError: If file not found or access denied
        """
        # For SharePoint URLs, we can use the /shares endpoint
        # Format: /shares/{encoded-url}/driveItem/content
        import base64

        encoded_url = base64.urlsafe_b64encode(
            sharepoint_url.encode()
        ).decode().rstrip("=")
        url = f"{self.base_url}/shares/u!{encoded_url}/driveItem/content"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=self.headers)
            response.raise_for_status()
            return response.content

    def parse_weekly_lookahead(
        self, excel_bytes: bytes, sheet_name: Optional[str] = None
    ) -> pl.DataFrame:
        """
        Parse weekly lookahead Excel file using polars with fastexcel engine.

        Args:
            excel_bytes: Excel file bytes
            sheet_name: Optional sheet name (uses first sheet if None)

        Returns:
            Polars DataFrame with parsed data

        Raises:
            Exception: If Excel parsing fails
        """
        # Use BytesIO to create a file-like object from bytes
        excel_buffer = BytesIO(excel_bytes)

        # Read Excel with polars using calamine (fastexcel) engine
        df = pl.read_excel(
            excel_buffer,
            engine="calamine",
            sheet_name=sheet_name,
            infer_schema_length=50,  # Analyze first 50 rows for schema inference
        )

        return df

    async def get_weekly_lookahead_data(
        self,
        site_id: Optional[str] = None,
        drive_id: Optional[str] = None,
        file_path: Optional[str] = None,
        sharepoint_url: Optional[str] = None,
        local_file_path: Optional[str] = None,
    ) -> pl.DataFrame:
        """
        Fetch and parse weekly lookahead Excel file.

        Supports three modes:
        1. SharePoint (site_id + drive_id + file_path)
        2. SharePoint URL (sharepoint_url)
        3. Local file (local_file_path) - for testing

        Args:
            site_id: SharePoint site ID (mode 1)
            drive_id: Document library drive ID (mode 1)
            file_path: File path within drive (mode 1)
            sharepoint_url: Full SharePoint URL (mode 2)
            local_file_path: Local file path (mode 3)

        Returns:
            Parsed DataFrame

        Raises:
            ValueError: If no valid mode is specified
            httpx.HTTPStatusError: If SharePoint fetch fails
        """
        # Mode 2: SharePoint URL (prioritize over local file)
        if sharepoint_url:
            excel_bytes = await self.get_excel_file_by_url(sharepoint_url)
            return self.parse_weekly_lookahead(excel_bytes)

        # Mode 3: Local file (for testing)
        if local_file_path:
            with open(local_file_path, "rb") as f:
                excel_bytes = f.read()
            return self.parse_weekly_lookahead(excel_bytes)

        # Mode 1: SharePoint site/drive/path
        if site_id and drive_id and file_path:
            excel_bytes = await self.get_excel_file(site_id, drive_id, file_path)
            return self.parse_weekly_lookahead(excel_bytes)

        raise ValueError(
            "Must provide either (site_id + drive_id + file_path), sharepoint_url, or local_file_path"
        )

    def extract_project_allocations(
        self, df: pl.DataFrame, target_date: str, person_name: Optional[str] = None
    ) -> list[dict]:
        """
        Extract project allocations for a specific date from the DataFrame.

        Excel structure:
        - Row 0: Day names (Mon, Tue, Wed, Thu, Fri)
        - Column 0: Person names
        - Week columns: W9, W10, etc. (ISO week numbers)
        - Each week has 5 columns (Mon-Fri)
        - Cells contain project names

        Args:
            df: Parsed DataFrame from weekly lookahead
            target_date: Date in YYYY-MM-DD format
            person_name: Optional person name to filter by. If None, aggregates all people.

        Returns:
            List of dicts with keys:
                - project_name: str
                - allocated_hours: float (7.4 * allocation_percent)
                - allocation_percent: float (0.0 to 1.0)
        """
        from datetime import datetime

        # Parse target date and get ISO week number
        date_obj = datetime.strptime(target_date, "%Y-%m-%d")
        week_num = date_obj.isocalendar()[1]  # ISO week number
        weekday = date_obj.weekday()  # 0=Monday, 6=Sunday

        # Find week column (e.g., "W46")
        week_col = f"W{week_num}"

        if week_col not in df.columns:
            # Week not found in Excel, return empty
            return []

        # Get the week column index
        week_col_idx = df.columns.index(week_col)

        # Calculate which day column to use (week_col + weekday offset)
        # W46 is Monday, W46+1 is Tuesday, etc.
        target_col_idx = week_col_idx + weekday

        if target_col_idx >= len(df.columns):
            return []

        # Get column name
        target_col_name = df.columns[target_col_idx]

        # Extract allocations for all people (or specific person)
        project_counts = {}

        for i in range(1, len(df)):  # Skip row 0 (header with day names)
            name_in_row = df[i, 0]

            # Skip empty rows
            if not name_in_row:
                continue

            # Filter by person if specified (flexible matching)
            # Matches if Excel name is contained in person_name or vice versa
            # e.g., "John" matches "John Smith"
            if person_name:
                person_lower = person_name.lower()
                row_lower = name_in_row.lower()
                if row_lower not in person_lower and person_lower not in row_lower:
                    continue

            # Get the project for this person on this day
            project = df[i, target_col_idx]

            if project and project.strip():
                project = project.strip()
                project_counts[project] = project_counts.get(project, 0) + 1

        # Calculate total allocations
        total_people = sum(project_counts.values())

        if total_people == 0:
            # No allocations found, return default
            return [
                {
                    "project_name": "General Work",
                    "allocation_percent": 1.0,
                }
            ]

        # Convert counts to percentages
        allocations = []
        for project, count in project_counts.items():
            allocation_percent = count / total_people

            allocations.append(
                {
                    "project_name": project,
                    "allocation_percent": allocation_percent,
                }
            )

        return allocations
