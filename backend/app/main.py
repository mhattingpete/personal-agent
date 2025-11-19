"""Main FastAPI application"""
import os
import json
import logging
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, dashboard, calendar, emails, plugins, config
from app.plugins import plugin_registry
from app.plugins.example_plugin import ExamplePlugin
from app.plugins.time_entry_plugin import TimeEntryPlugin

# Configure logging
log_dir = os.path.expanduser("~/.personal-agent/logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, f"backend-{datetime.now().strftime('%Y%m%d')}.log")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()  # Also log to console
    ]
)

logger = logging.getLogger(__name__)
logger.info(f"Logging to {log_file}")

app = FastAPI(
    title="Personal Agent API",
    description="Backend API for Personal Agent web app",
    version="0.1.0",
)

# Configure CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def load_config_on_startup():
    """Reload config on startup to pick up any changes"""
    from app.config import _load_settings
    global settings
    settings = _load_settings()


@app.on_event("startup")
async def initialize_database():
    """Initialize database tables on startup"""
    from app.database import init_db

    try:
        await init_db()
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"Warning: Database initialization failed: {e}")


# Register plugins
plugin_registry.register(ExamplePlugin())
plugin_registry.register(TimeEntryPlugin())

# Include routers
app.include_router(config.router, prefix="/api/config", tags=["config"])
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(calendar.router, prefix="/api/calendar", tags=["calendar"])
app.include_router(emails.router, prefix="/api/emails", tags=["emails"])
app.include_router(plugins.router, prefix="/api/plugins", tags=["plugins"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Personal Agent API", "status": "running"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}
