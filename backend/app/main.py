"""Main FastAPI application"""
import os
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, dashboard, calendar, emails, plugins, config
from app.plugins import plugin_registry
from app.plugins.example_plugin import ExamplePlugin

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


# Register plugins
plugin_registry.register(ExamplePlugin())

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
