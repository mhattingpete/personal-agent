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


class ClassificationConfig(BaseModel):
    """Classification configuration model"""

    provider: str  # "agent_sdk" or "api"
    anthropic_api_key: str | None = None  # Required if provider is "api"


class ClassificationConfigResponse(BaseModel):
    """Classification configuration response"""

    provider: str
    configured: bool
    ready: bool
    message: str


class SharePointConfig(BaseModel):
    """SharePoint configuration model"""

    enabled: bool = False
    sharepoint_url: str | None = None  # Full SharePoint URL to Excel file
    local_file_path: str | None = None  # For testing with local file


class SharePointConfigResponse(BaseModel):
    """SharePoint configuration response"""

    enabled: bool
    configured: bool
    sharepoint_url: str | None = None
    local_file_path: str | None = None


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


@router.get("/classification", response_model=ClassificationConfigResponse)
async def get_classification_config():
    """
    Get classification provider configuration status.

    Returns current provider, whether it's configured, and if it's ready to use.
    """
    config = load_config()

    provider = config.get("classification_provider", "agent_sdk")
    has_api_key = bool(config.get("anthropic_api_key"))

    configured = True
    ready = True
    message = ""

    if provider == "agent_sdk":
        message = "Agent SDK with agentic reasoning" if has_api_key else "Agent SDK (requires API key)"
        ready = has_api_key  # For now, Agent SDK still needs API key
    elif provider == "api":
        configured = has_api_key
        ready = has_api_key
        message = "Direct API classifier ready" if has_api_key else "Direct API requires ANTHROPIC_API_KEY"
    else:
        configured = False
        ready = False
        message = f"Unknown provider: {provider}"

    return ClassificationConfigResponse(
        provider=provider,
        configured=configured,
        ready=ready,
        message=message,
    )


@router.post("/classification")
async def save_classification_config(classification_config: ClassificationConfig):
    """
    Save classification provider configuration.

    Validates provider and API key requirements before saving.
    """
    # Validate provider
    if classification_config.provider not in ["agent_sdk", "api"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid provider: {classification_config.provider}. Must be 'agent_sdk' or 'api'.",
        )

    # Validate API key requirement
    if (
        classification_config.provider == "api"
        and not classification_config.anthropic_api_key
    ):
        raise HTTPException(
            status_code=400,
            detail="ANTHROPIC_API_KEY is required when provider is 'api'.",
        )

    # Load existing config
    config = load_config()

    # Update classification settings
    config["classification_provider"] = classification_config.provider
    if classification_config.anthropic_api_key:
        config["anthropic_api_key"] = classification_config.anthropic_api_key
    elif "anthropic_api_key" in config:
        # Clear API key if not provided
        del config["anthropic_api_key"]

    # Update environment variables for current session
    os.environ["CLASSIFICATION_PROVIDER"] = classification_config.provider
    if classification_config.anthropic_api_key:
        os.environ["ANTHROPIC_API_KEY"] = classification_config.anthropic_api_key
    else:
        os.environ.pop("ANTHROPIC_API_KEY", None)

    save_config(config)

    return {"status": "success", "message": "Classification configuration saved successfully"}


@router.get("/sharepoint", response_model=SharePointConfigResponse)
async def get_sharepoint_config():
    """
    Get SharePoint configuration status.

    Returns whether time entry suggestions are enabled and configured.
    """
    config = load_config()

    enabled = config.get("sharepoint_enabled", False)
    sharepoint_url = config.get("sharepoint_file_url")
    local_file_path = config.get("local_excel_file")

    configured = bool(sharepoint_url or local_file_path)

    return SharePointConfigResponse(
        enabled=enabled,
        configured=configured,
        sharepoint_url=sharepoint_url,
        local_file_path=local_file_path,
    )


@router.post("/sharepoint")
async def save_sharepoint_config(sharepoint_config: SharePointConfig):
    """
    Save SharePoint configuration for time entry suggestions.

    Requires either sharepoint_url or local_file_path to be set.
    """
    # Validate that at least one file location is provided if enabled
    if sharepoint_config.enabled:
        if not sharepoint_config.sharepoint_url and not sharepoint_config.local_file_path:
            raise HTTPException(
                status_code=400,
                detail="Either sharepoint_url or local_file_path must be provided when enabled.",
            )

    # Load existing config
    config = load_config()

    # Update SharePoint settings
    config["sharepoint_enabled"] = sharepoint_config.enabled

    if sharepoint_config.sharepoint_url:
        config["sharepoint_file_url"] = sharepoint_config.sharepoint_url
    elif "sharepoint_file_url" in config:
        del config["sharepoint_file_url"]

    if sharepoint_config.local_file_path:
        config["local_excel_file"] = sharepoint_config.local_file_path
    elif "local_excel_file" in config:
        del config["local_excel_file"]

    # Update environment variables for current session
    os.environ["SHAREPOINT_ENABLED"] = str(sharepoint_config.enabled)
    if sharepoint_config.sharepoint_url:
        os.environ["SHAREPOINT_FILE_URL"] = sharepoint_config.sharepoint_url
    if sharepoint_config.local_file_path:
        os.environ["LOCAL_EXCEL_FILE"] = sharepoint_config.local_file_path

    save_config(config)

    return {"status": "success", "message": "SharePoint configuration saved successfully"}
