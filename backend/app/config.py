"""Application configuration"""
import os
import json
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Microsoft OAuth Configuration
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    microsoft_tenant_id: str = "common"
    microsoft_redirect_uri: str = "http://localhost:3000/auth/callback"

    # MCP Configuration
    outlook_mcp_path: str = ""

    # Email Classification Configuration
    classification_provider: str = "agent_sdk"  # "agent_sdk" or "api"
    anthropic_api_key: str = ""  # Required only if classification_provider = "api"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        # Don't fail if .env doesn't exist
        env_file_exists = False
        # Ignore extra environment variables
        extra = "ignore"


def _load_settings():
    """Load settings from .env and config file (config file takes precedence)"""
    settings = Settings()

    # Override with config file if it exists
    config_file = Path.home() / ".personal-agent" / "config.json"
    if config_file.exists():
        try:
            with open(config_file, "r") as f:
                cfg = json.load(f)
                if cfg.get("client_id"):
                    settings.microsoft_client_id = cfg["client_id"]
                    os.environ["MICROSOFT_CLIENT_ID"] = cfg["client_id"]
                if cfg.get("client_secret"):
                    settings.microsoft_client_secret = cfg["client_secret"]
                    os.environ["MICROSOFT_CLIENT_SECRET"] = cfg["client_secret"]
                if cfg.get("tenant_id"):
                    settings.microsoft_tenant_id = cfg["tenant_id"]
                    os.environ["MICROSOFT_TENANT_ID"] = cfg["tenant_id"]
                # Classification configuration
                if cfg.get("classification_provider"):
                    settings.classification_provider = cfg["classification_provider"]
                    os.environ["CLASSIFICATION_PROVIDER"] = cfg["classification_provider"]
                if cfg.get("anthropic_api_key"):
                    settings.anthropic_api_key = cfg["anthropic_api_key"]
                    os.environ["ANTHROPIC_API_KEY"] = cfg["anthropic_api_key"]
        except Exception as e:
            print(f"Warning: Failed to load config: {e}")

    return settings


settings = _load_settings()
