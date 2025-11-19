# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Personal Agent is a modern web application with Microsoft Outlook integration, built with a FastAPI backend and Next.js frontend. The app displays daily calendar events, emails requiring response, and provides an extensible plugin system for custom widgets.

## Important: Docker Commands

**CRITICAL:** All Docker-related commands must be run with `dangerouslyDisableSandbox: true` due to Docker socket permissions:
- `make dev` - Start development servers
- `make down` - Stop servers
- `make logs` - View logs
- `docker logs ...` - View container logs
- `docker exec ...` - Execute commands in containers

This is a known Docker Desktop limitation on macOS with custom socket paths.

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

## AI Email Classification (Implemented)

The app now uses intelligent AI classification to determine which emails require user response/action.

### Architecture

**Two Provider Options:**
1. **Agent SDK** (`agent_sdk`) - Uses Claude Code subscription with Claude 4.5 Haiku
   - **No API key required** - uses your Claude Code subscription
   - Fast and efficient classification
   - Recommended for most users
2. **Direct API** (`api`) - Standard Claude Messages API with structured outputs
   - Requires `ANTHROPIC_API_KEY`
   - Uses Claude 3.5 Sonnet
   - Good for users who want to use their own API key

### Configuration

**Via Web UI** (http://localhost:3000/setup):
- Select classification provider (Agent SDK or API)
- **Agent SDK**: No API key needed - uses Claude Code subscription
  - **First-time Docker setup**: Run `./setup-claude-auth.sh` to authenticate Claude CLI in container
- **Direct API**: Enter `ANTHROPIC_API_KEY`
- Settings saved to `~/.personal-agent/config.json`

**Via .env**:
```env
CLASSIFICATION_PROVIDER=agent_sdk  # Uses Claude Code (no API key needed)
# or
CLASSIFICATION_PROVIDER=api        # Requires API key below
ANTHROPIC_API_KEY=sk-ant-your-key-here  # Only needed for "api" provider
```

**Agent SDK Authentication (Docker)**:

When using `agent_sdk` provider in Docker, you need to authenticate Claude CLI once:

```bash
# Run the setup script from project root
./setup-claude-auth.sh

# Or manually:
docker exec -it personal-agent-backend-1 claude setup-token
```

This creates a long-lived authentication token that is saved to `~/.claude/` (mounted from your host machine), so it persists across container restarts.

### How It Works

1. **Fetch emails**: Unread emails from inbox
2. **Check cache**: 7-day TTL cache in SQLite (`~/.personal-agent/personal-agent.db`)
3. **Classify uncached**: Fetch full email body, batch classify with AI
4. **Save results**: Cache classification with provider tracking
5. **Return filtered**: Emails requiring response, sorted by confidence

### Classification Criteria

**Requires Response (true) if:**
- Contains direct questions to user
- Requests action (approve, review, complete task)
- Has time-sensitive deadlines
- User is primary recipient (To: field)

**Doesn't Require Response (false) if:**
- Automated/newsletter/notifications
- Purely informational
- User only CC'd
- Confirmations/receipts

### Key Files

- **Service**: `backend/app/services/email_classification_service.py`
- **Classifiers**:
  - `backend/app/services/classifiers/agent_sdk_classifier.py`
  - `backend/app/services/classifiers/api_classifier.py`
- **Repository**: `backend/app/repositories/classification_repo.py`
- **Database**: `backend/app/db_models.py` (EmailClassification model)
- **API**: `backend/app/api/emails.py` (GET /api/emails/requires-response)
- **Config**: `backend/app/api/config.py` (GET/POST /api/config/classification)

### Testing

```bash
# Run all tests (33 tests)
uv run pytest backend/tests/ -v

# Specific test files
pytest backend/tests/test_api_classifier.py
pytest backend/tests/test_classification_repo.py
```

### Cost Optimization

- **7-day cache** reduces repeated classifications by ~80%
- **Batch processing** for uncached emails
- **Agent SDK**: Uses Claude Code subscription (no additional cost per email)
  - Recommended for Claude Code users
- **Direct API**: ~$0.003 per email (Claude Sonnet)
  - Monthly estimate: <$1 for typical usage (50 emails/day)

### API Response Example

```json
{
  "id": "email-123",
  "subject": "Can you review this PR?",
  "from_email": "colleague@example.com",
  "ai_classification": {
    "requires_response": true,
    "confidence": 0.9,
    "reasoning": "Email contains direct question requesting PR review",
    "provider": "agent_sdk",
    "model_version": "claude-3-5-sonnet-20241022"
  }
}
```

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
