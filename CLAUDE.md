# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Personal Agent is a modern web application with Microsoft Outlook integration, built with a FastAPI backend and Next.js frontend. The app displays daily calendar events, emails requiring response, and provides an extensible plugin system for custom widgets.

## Development Commands

### Quick Start
```bash
make setup              # First-time setup (creates .env, installs dependencies)
make dev                # Run both backend and frontend with Docker Compose (recommended)
make dev-build          # Build and run development mode
```

### Development with Docker (Primary Workflow)
```bash
make dev                # Start development mode with hot reload (docker-compose.dev.yml)
make down               # Stop all services
make logs               # View logs from all services (defaults to dev mode)
make logs-backend       # Backend logs only
make logs-frontend      # Frontend logs only
```

### Production Docker
```bash
make build              # Build production Docker images
make up                 # Start production mode (docker-compose.yml)
make logs-prod          # View production logs
```

### Testing & Code Quality
```bash
pytest                  # Run backend tests
make test               # Same as pytest
make lint               # Lint both backend and frontend
make format             # Format code (black for backend, prettier for frontend)
```

### Cleanup
```bash
make clean              # Remove __pycache__, .next, node_modules, build artifacts
```

## Architecture Overview

### Backend (FastAPI + Python 3.11+)

**Entry Points:**
- Development uses Docker Compose (docker-compose.dev.yml) for both services

**Key Components:**
- `backend/app/api/` - API route handlers
  - `auth.py` - Microsoft OAuth flow (login URL, callback, token refresh)
  - `dashboard.py` - Dashboard summary endpoint
  - `calendar.py` - Calendar events (today, upcoming)
  - `emails.py` - Email endpoints (requires-response, unread)
  - `plugins.py` - Plugin management endpoints
  - `config.py` - OAuth configuration endpoints (for web UI setup)
- `backend/app/services/` - Business logic
  - `outlook.py` - Microsoft Graph API integration
  - `mcp_client.py` - MCP (Model Context Protocol) client for Outlook integration
- `backend/app/plugins/` - Plugin system
  - `__init__.py` - Plugin base class and PluginRegistry
  - `example_plugin.py` - Example plugin implementation
- `backend/app/config.py` - Configuration loading (supports .env and ~/.personal-agent/config.json)
- `backend/app/models.py` - Pydantic models

**Configuration:**
- **Primary method:** Web UI at http://localhost:3000/setup (saves to `~/.personal-agent/config.json`)
- **Alternative:** `.env` file in project root
- Configuration hierarchy: Web UI config → .env → defaults
- Config file is mounted as Docker volume so containers can access it
- Required settings: `MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET`, `MICROSOFT_TENANT_ID`

### Frontend (Next.js 14 + React + TypeScript)

**Structure:**
- `frontend/app/` - Next.js App Router pages
  - `page.tsx` - Root page (redirects to /auth or /dashboard)
  - `auth/page.tsx` - Login page
  - `auth/callback/page.tsx` - OAuth callback handler
  - `setup/page.tsx` - Web UI for configuring OAuth credentials
  - `dashboard/page.tsx` - Main dashboard view
- `frontend/components/` - React components
  - `dashboard/` - Dashboard-specific widgets
  - `ui/` - shadcn/ui components
- `frontend/lib/` - Utilities
  - `api-client.ts` - Backend API wrapper
  - `auth.ts` - Auth helpers
  - `utils.ts` - General utilities

**Styling:**
- Tailwind CSS with custom neon cyberpunk theme
- Colors defined in `tailwind.config.ts` (neon-cyan, neon-purple, neon-pink, dark backgrounds)
- Glass morphism effects with backdrop-blur

## Plugin System

Plugins extend the dashboard with custom widgets. To create a plugin:

1. Create a new file in `backend/app/plugins/`
2. Extend the `Plugin` base class from `backend/app/plugins/__init__.py`
3. Implement required properties: `name`, `description`, `version`
4. Implement methods: `initialize()`, `get_widget_data(access_token)`
5. Register in `backend/app/main.py`: `plugin_registry.register(YourPlugin())`

**Example:**
```python
from app.plugins import Plugin

class MyPlugin(Plugin):
    @property
    def name(self) -> str:
        return "my-plugin"

    @property
    def description(self) -> str:
        return "My custom plugin"

    @property
    def version(self) -> str:
        return "1.0.0"

    async def initialize(self) -> None:
        pass

    async def get_widget_data(self, access_token: str) -> dict:
        return {"title": "My Widget", "data": {...}}
```

## AI/ML Integration Guidelines

### When to Use AI/ML in This Project

**For Agentic/Complex LLM Tasks:**
- Use **Anthropic's Claude SDK** for agent-based workflows, complex reasoning, or multi-step tasks
- Examples: Email summarization, intelligent response drafting, complex calendar analysis
- Configure with `ANTHROPIC_API_KEY` environment variable

**For Simple Classification/Embeddings:**
- Use lightweight models from `sentence-transformers`, `transformers`, or similar libraries
- Examples: Email category classification, priority detection, topic clustering
- Run locally to minimize API costs and latency
- Recommended models:
  - `sentence-transformers/all-MiniLM-L6-v2` - Fast, efficient embeddings
  - `distilbert-base-uncased` - Lightweight text classification
  - `facebook/bart-large-mnli` - Zero-shot classification

**Current State:**
- Email "classification" in `backend/app/services/outlook.py` currently uses basic keyword matching
- Consider upgrading to semantic classification using sentence-transformers for better accuracy

## Microsoft OAuth Setup

The app requires Microsoft Azure OAuth app registration. **Configure via the web UI** (recommended) or optionally via `.env` file.

### Option 1: Web UI Setup (Recommended)

1. Start the application: `make dev`
2. Open http://localhost:3000 - you'll be automatically redirected to `/setup`
3. Follow the on-screen instructions to create an Azure OAuth app
4. Enter your credentials in the web form and click "Save Configuration"
5. You're done! No need to restart services.

**Azure Portal Steps:**
- Go to https://portal.azure.com/#blade/Microsoft_AAD_RegisteredApps/ApplicationsListBlade
- Click "New registration"
- Name: Your choice (e.g., "Personal Agent" or "planner-app")
- Redirect URI: `http://localhost:3000/auth/callback` (Web platform)
- Copy the **Application (client) ID** and **Directory (tenant) ID**
- Go to "Certificates & secrets" → Create new client secret → Copy the **secret value**
- Go to "API permissions" → Add: `Mail.Read`, `Calendars.Read`, `User.Read`
- Grant admin consent if required

### Option 2: .env File (Alternative)

If you prefer file-based configuration:

1. Create `.env` file: `cp .env.example .env`
2. Add credentials:
   ```env
   MICROSOFT_CLIENT_ID=your_client_id_here
   MICROSOFT_CLIENT_SECRET=your_client_secret_here
   MICROSOFT_TENANT_ID=your_tenant_id_or_common
   ```
3. Restart: `make down && make dev`

**Note:** Web UI config takes precedence over `.env` if both exist.

## API Endpoints

### Authentication
- `GET /api/auth/login-url` - Get OAuth login URL
- `POST /api/auth/callback` - Exchange code for tokens
- `POST /api/auth/refresh` - Refresh access token

### Dashboard & Data
- `GET /api/dashboard/summary` - Dashboard summary
- `GET /api/calendar/events/today` - Today's events
- `GET /api/calendar/events/upcoming?days=7` - Upcoming events
- `GET /api/emails/requires-response` - Emails requiring response
- `GET /api/emails/unread` - Unread emails

### Plugins
- `GET /api/plugins/list` - List all plugins
- `GET /api/plugins/{plugin_name}/data` - Get plugin widget data

### Configuration
- `GET /api/config/status` - Check if OAuth is configured
- `POST /api/config/save` - Save OAuth credentials (from web UI)
- `DELETE /api/config/delete` - Delete saved configuration


## Package Management

- **Backend:** Uses `uv` (fast Python package manager)
  - Install: `uv pip install -e .`
  - Dev dependencies: `uv pip install -e ".[dev]"`
- **Frontend:** Standard npm
  - Install: `cd frontend && npm install`

## Development Notes

### Running Tests
```bash
pytest                           # Run all backend tests
pytest backend/tests/test_api.py # Run specific test file
```

### Adding Dependencies
```bash
# Backend: Edit pyproject.toml, then:
uv pip install -e .

# Frontend:
cd frontend
npm install <package-name>
```

### Docker Development
- Production: Uses multi-stage builds (see `backend/Dockerfile`, `frontend/Dockerfile`)
- Development: `docker-compose.dev.yml` mounts volumes for hot reload
- Both services connect via `personal-agent-network` bridge network

### CORS Configuration
Backend allows `http://localhost:3000` by default. Update `backend/app/main.py` if deploying to different origins.

## Important File Paths

- **Backend app:** `backend/app/main.py`
- **Frontend app:** `frontend/app/layout.tsx`, `frontend/app/page.tsx`
- **Config:** `~/.personal-agent/config.json` (web UI) or `.env` (fallback)
- **Docker compose:** `docker-compose.dev.yml` (development), `docker-compose.yml` (production)
- **Plugin registry:** `backend/app/plugins/__init__.py`
- **API client:** `frontend/lib/api-client.ts`
