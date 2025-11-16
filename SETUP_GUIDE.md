# Personal Agent - Quick Setup Guide

## 🚀 Super Easy Setup (No .env editing required!)

### Step 1: Start the App
```bash
make up
# OR
docker-compose up
```

### Step 2: Open Your Browser
Go to: **http://localhost:3000**

You'll automatically be redirected to the setup page!

### Step 3: Create Microsoft OAuth App

1. Open [Azure Portal](https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade)
2. Click **"New registration"**
3. Fill in:
   - **Name**: Personal Agent
   - **Redirect URI**: `http://localhost:3000/auth/callback` (Web)
4. Click **"Register"**
5. Copy the **Application (client) ID**
6. Go to **"Certificates & secrets"** → **"New client secret"**
7. Copy the **secret value** (⚠️ Only shown once!)
8. Go to **"API permissions"**:
   - Add `Mail.Read`
   - Add `Calendars.Read`
   - Add `User.Read`
   - Click **"Grant admin consent"**

### Step 4: Configure in Web UI

1. Paste your **Client ID** in the setup page
2. Paste your **Client Secret**
3. Click **"Save Configuration"**
4. Done! 🎉

You'll be redirected to login with Microsoft.

## 🔄 User Flow

```
1. First Visit → Setup Page (/setup)
   ↓
2. Configure OAuth Credentials
   ↓
3. Auto-redirect to Login (/auth)
   ↓
4. Sign in with Microsoft
   ↓
5. Dashboard! (/dashboard)
```

## ⚙️ Updating Configuration

Click the **⚙️ Settings** icon in the dashboard header to update your OAuth credentials anytime.

## 🔒 Security

- Credentials are stored in: `~/.personal-agent/config.json`
- File permissions: `600` (only you can read/write)
- Not stored in the repository
- Backend loads config on startup

## 📝 Alternative: Manual .env Setup

If you prefer the old way:

```bash
cp .env.example .env
# Edit .env with your credentials
make up
```

---

**That's it!** No more manual .env file editing required. 🎊
