"""
Helper script to get SharePoint site ID, drive ID, and file path.

Run after adding Files.Read scope and getting an access token:
    uv run python3 get_sharepoint_info.py YOUR_ACCESS_TOKEN
"""

import sys
import httpx
import asyncio


async def get_sharepoint_info(access_token: str, site_url: str):
    """Get SharePoint site and drive information."""

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    base_url = "https://graph.microsoft.com/v1.0"

    async with httpx.AsyncClient() as client:
        # Get site information from URL
        # Example: https://yourcompany.sharepoint.com/sites/YourSite
        # Extract hostname and site path
        from urllib.parse import urlparse
        parsed = urlparse(site_url)
        hostname = parsed.hostname
        site_path = parsed.path

        print(f"🔍 Looking up SharePoint site...")
        print(f"   Hostname: {hostname}")
        print(f"   Path: {site_path}")
        print()

        # Get site by path
        site_url_api = f"{base_url}/sites/{hostname}:{site_path}"

        try:
            response = await client.get(site_url_api, headers=headers)
            response.raise_for_status()
            site_data = response.json()

            site_id = site_data["id"]
            site_name = site_data.get("displayName", "Unknown")

            print(f"✅ Found site: {site_name}")
            print(f"   Site ID: {site_id}")
            print()

            # Get drives for this site
            drives_url = f"{base_url}/sites/{site_id}/drives"
            response = await client.get(drives_url, headers=headers)
            response.raise_for_status()
            drives_data = response.json()

            print(f"📁 Available drives:")
            for drive in drives_data.get("value", []):
                drive_id = drive["id"]
                drive_name = drive.get("name", "Unknown")
                drive_type = drive.get("driveType", "Unknown")
                print(f"   - {drive_name} ({drive_type})")
                print(f"     Drive ID: {drive_id}")
            print()

            # Show example usage
            if drives_data.get("value"):
                first_drive = drives_data["value"][0]
                print("📋 Example configuration:")
                print(f'   site_id = "{site_id}"')
                print(f'   drive_id = "{first_drive["id"]}"')
                print(f'   file_path = "/Innovation Weekly lookahaed.xlsx"')
                print()
                print("Or use the SharePoint URL directly in the setup page!")

        except httpx.HTTPStatusError as e:
            print(f"❌ Error: {e}")
            print(f"   Status: {e.response.status_code}")
            print(f"   Response: {e.response.text}")
            print()
            print("💡 Make sure:")
            print("   1. Files.Read scope is added to your Azure app")
            print("   2. Admin consent is granted")
            print("   3. Access token includes Files.Read scope")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: uv run python3 get_sharepoint_info.py YOUR_ACCESS_TOKEN [SITE_URL]")
        print()
        print("Example:")
        print("  uv run python3 get_sharepoint_info.py eyJ0... https://yourcompany.sharepoint.com/sites/YourSite")
        sys.exit(1)

    access_token = sys.argv[1]
    site_url = sys.argv[2] if len(sys.argv) > 2 else input("Enter SharePoint site URL: ")

    asyncio.run(get_sharepoint_info(access_token, site_url))
