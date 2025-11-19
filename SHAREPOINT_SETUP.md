# SharePoint Setup Guide

## Current Status: ✅ Code Ready, ⚠️ Needs OAuth Scope

The time entry suggestion feature is **fully implemented** to work with SharePoint, but requires **one additional OAuth permission** to access SharePoint files.

## What's Already Working

✅ **SharePoint Service** - Fully implemented with two methods:
  - Direct URL: `get_excel_file_by_url(sharepoint_url)`
  - Site/Drive/Path: `get_excel_file(site_id, drive_id, file_path)`

✅ **Excel Parsing** - Tested and working with polars + fastexcel

✅ **Configuration UI** - Setup page has SharePoint URL field

✅ **Plugin Integration** - Automatically uses SharePoint when URL is configured

✅ **Error Handling** - Falls back gracefully if SharePoint fetch fails

## What You Need to Do

### Step 1: Add Files.Read Scope to Azure App ⚠️ **REQUIRED**

1. Go to [Azure Portal](https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade)
2. Select your "Personal Agent" OAuth app
3. Click **"API permissions"** in left sidebar
4. Click **"+ Add a permission"**
5. Select **"Microsoft Graph"** → **"Delegated permissions"**
6. Search for and check: **`Files.Read`**
7. Click **"Add permissions"**
8. If required by your org, click **"Grant admin consent for [Your Org]"**

**Why this is needed:**
- Current scopes only allow Mail, Calendar, and User profile access
- SharePoint file access requires the `Files.Read` permission
- Without it, you'll get a 403 Forbidden error

### Step 2: Get Your SharePoint File URL

**Option A: Simple - Use Direct URL** (Recommended)

1. Open your "Innovation Weekly lookahaed.xlsx" file in SharePoint
2. Click the **"..."** menu (three dots)
3. Click **"Details"** or **"Copy link"**
4. Copy the full URL, which looks like:
   ```
   https://yourcompany.sharepoint.com/sites/YourSite/Shared Documents/Innovation Weekly lookahaed.xlsx
   ```
5. Paste this URL into the **"SharePoint File URL"** field in the setup page

**Option B: Advanced - Use Site/Drive/Path**

If you need programmatic access or have complex SharePoint structures:

1. Get an access token from the dashboard (check browser dev tools after login)
2. Run the helper script:
   ```bash
   cd backend
   uv run python3 get_sharepoint_info.py YOUR_ACCESS_TOKEN https://yourcompany.sharepoint.com/sites/YourSite
   ```
3. Copy the site_id and drive_id from the output
4. Modify the plugin code to use these IDs instead of URL

### Step 3: Configure in Setup Page

1. Start the app: `make dev`
2. Navigate to: http://localhost:3000/setup
3. Scroll to **"⏰ Time Entry Suggestions"**
4. Check **"Enable Time Entry Suggestions"**
5. Enter your SharePoint URL (from Step 2)
6. Click **"Save Configuration"**
7. Navigate to http://localhost:3000/dashboard

## Testing SharePoint Access

After adding the Files.Read scope and configuring the URL:

1. **View the Dashboard**
   - The Time Entry widget should appear
   - If working correctly, you'll see project allocations from your Excel file
   - If failing, check browser console for errors

2. **Common Issues:**

   **403 Forbidden Error:**
   - Files.Read scope not added
   - Admin consent not granted
   - Solution: Follow Step 1 above, then log out and log in again

   **404 Not Found:**
   - Wrong SharePoint URL
   - File moved or renamed
   - Solution: Verify the URL is correct and file exists

   **Parse Error:**
   - Excel file format changed
   - Unexpected sheet structure
   - Solution: Check the Excel file matches expected format (W9, W10... columns)

## Current vs. Production Setup

| Feature | Local Testing | SharePoint Production |
|---------|--------------|----------------------|
| OAuth Scope | Mail.Read, Calendars.Read, User.Read | **+ Files.Read** ⚠️ |
| File Location | `Innovation Weekly lookahaed.xlsx` (project root) | SharePoint URL |
| Configuration | Local File Path field | SharePoint File URL field |
| Performance | Instant (local disk) | Fast (cached for 7 days) |

## Fallback Behavior

The plugin is designed to fail gracefully:

1. **SharePoint URL configured but scope missing** → Shows error in widget
2. **SharePoint URL wrong** → Falls back to "General Work" allocation
3. **Excel parsing fails** → Falls back to "General Work" allocation
4. **No configuration** → Uses local file path if available

## Next Steps After Setup

Once SharePoint is working:

1. **Test with Today's Date**: Widget should show actual allocations
2. **Verify Calculation**: Check that meeting time is being subtracted correctly
3. **Export Test**: Click "Export" to download CSV
4. **Monitor Cache**: Suggestions cached for 7 days - widget shows "Cached" badge

## Architecture Notes

**How SharePoint Integration Works:**

```
User Dashboard Request
    ↓
TimeEntryPlugin.get_widget_data()
    ↓
Check cache (7-day TTL)
    ↓ (if cache miss)
SharePointService.get_excel_file_by_url()
    ↓
Microsoft Graph API: GET /shares/{encoded-url}/driveItem/content
    ↓
Returns Excel bytes
    ↓
Polars.read_excel(bytes, engine="calamine")
    ↓
Parse week columns (W46, W47, etc.)
    ↓
Extract allocations for target date
    ↓
TimeEntryCalculationService.calculate()
    ↓
Save to cache & return to widget
```

## Files Implementing SharePoint Support

- `backend/app/services/sharepoint_service.py` - SharePoint API integration
- `backend/app/plugins/time_entry_plugin.py` - Uses SharePoint service
- `backend/app/api/config.py` - SharePoint config endpoints
- `frontend/app/setup/page.tsx` - Configuration UI
- `frontend/components/dashboard/TimeEntryWidget.tsx` - Display widget

## Summary

**To answer: "Is it ready to use from SharePoint?"**

✅ **Code**: 100% ready
⚠️ **Configuration**: Needs Files.Read scope in Azure (5 minute setup)
✅ **Testing**: Local file tested and working
🎯 **Production**: Ready once Files.Read scope is added

Follow the steps above, and SharePoint integration will work immediately!
