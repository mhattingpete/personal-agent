"""Configuration endpoints"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import os
import json
from pathlib import Path

router = APIRouter()


class OAuthConfig(BaseModel):
    """OAuth configuration model"""

    client_id: str
    client_secret: str
    tenant_id: str = "common"


class OAuthConfigResponse(BaseModel):
    """OAuth configuration response (without secret)"""

    configured: bool
    client_id: str | None = None
    tenant_id: str | None = None


CONFIG_FILE = Path.home() / ".personal-agent" / "config.json"


def load_config() -> dict:
    """Load configuration from file"""
    if not CONFIG_FILE.exists():
        return {}

    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(config: dict) -> None:
    """Save configuration to file"""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=2)
        # Set restrictive permissions
        CONFIG_FILE.chmod(0o600)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save config: {str(e)}")


@router.get("/status", response_model=OAuthConfigResponse)
async def get_config_status():
    """Get OAuth configuration status (without secret)"""
    config = load_config()

    return OAuthConfigResponse(
        configured=bool(config.get("client_id") and config.get("client_secret")),
        client_id=config.get("client_id"),
        tenant_id=config.get("tenant_id", "common"),
    )


@router.post("/save")
async def save_oauth_config(oauth_config: OAuthConfig):
    """Save OAuth configuration"""
    config = load_config()

    # Update config
    config["client_id"] = oauth_config.client_id
    config["client_secret"] = oauth_config.client_secret
    config["tenant_id"] = oauth_config.tenant_id

    # Also update environment variables for current session
    os.environ["MICROSOFT_CLIENT_ID"] = oauth_config.client_id
    os.environ["MICROSOFT_CLIENT_SECRET"] = oauth_config.client_secret
    os.environ["MICROSOFT_TENANT_ID"] = oauth_config.tenant_id

    save_config(config)

    return {"status": "success", "message": "Configuration saved successfully"}


@router.delete("/delete")
async def delete_oauth_config():
    """Delete OAuth configuration"""
    if CONFIG_FILE.exists():
        CONFIG_FILE.unlink()

    # Clear environment variables
    os.environ.pop("MICROSOFT_CLIENT_ID", None)
    os.environ.pop("MICROSOFT_CLIENT_SECRET", None)
    os.environ.pop("MICROSOFT_TENANT_ID", None)

    return {"status": "success", "message": "Configuration deleted successfully"}
