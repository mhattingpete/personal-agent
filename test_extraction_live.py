import sys
sys.path.insert(0, "/app")
from app.services.sharepoint_service import SharePointService
import polars as pl
from datetime import datetime

service = SharePointService("dummy_token")
df = pl.read_excel("/app/Innovation Weekly lookahaed.xlsx", engine="calamine")

today = datetime.now().strftime("%Y-%m-%d")
print(f"Extracting allocations for: {today}")

allocations = service.extract_project_allocations(df, today)

print(f"\nExtracted {len(allocations)} project(s):")
for alloc in allocations:
    proj = alloc["project_name"]
    pct = alloc["allocation_percent"] * 100
    print(f"   - {proj}: {pct:.1f}%")
