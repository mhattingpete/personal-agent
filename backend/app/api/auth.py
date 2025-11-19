"""Authentication endpoints"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import msal

from app.config import settings

router = APIRouter()


class AuthRequest(BaseModel):
    """Authentication request model"""

    code: str


class AuthResponse(BaseModel):
    """Authentication response model"""

    access_token: str
    refresh_token: str
    expires_in: int


@router.get("/login-url")
async def get_login_url():
    """Get Microsoft OAuth login URL"""
    authority = f"https://login.microsoftonline.com/{settings.microsoft_tenant_id}"
    app = msal.ConfidentialClientApplication(
        settings.microsoft_client_id,
        authority=authority,
        client_credential=settings.microsoft_client_secret,
    )

    auth_url = app.get_authorization_request_url(
        scopes=[
            "https://graph.microsoft.com/Mail.Read",
            "https://graph.microsoft.com/Calendars.Read",
            "https://graph.microsoft.com/User.Read",
            # "https://graph.microsoft.com/Files.Read",  # Commented out - requires admin consent
        ],
        redirect_uri=settings.microsoft_redirect_uri,
    )

    return {"auth_url": auth_url}


@router.post("/callback", response_model=AuthResponse)
async def auth_callback(auth_request: AuthRequest):
    """Handle OAuth callback and exchange code for tokens"""
    authority = f"https://login.microsoftonline.com/{settings.microsoft_tenant_id}"
    app = msal.ConfidentialClientApplication(
        settings.microsoft_client_id,
        authority=authority,
        client_credential=settings.microsoft_client_secret,
    )

    try:
        result = app.acquire_token_by_authorization_code(
            auth_request.code,
            scopes=[
                "https://graph.microsoft.com/Mail.Read",
                "https://graph.microsoft.com/Calendars.Read",
                "https://graph.microsoft.com/User.Read",
                # "https://graph.microsoft.com/Files.Read",  # Commented out - requires admin consent
            ],
            redirect_uri=settings.microsoft_redirect_uri,
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result.get("error_description"))

        return AuthResponse(
            access_token=result["access_token"],
            refresh_token=result.get("refresh_token", ""),
            expires_in=result["expires_in"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/refresh", response_model=AuthResponse)
async def refresh_token(refresh_token: str):
    """Refresh access token using refresh token"""
    authority = f"https://login.microsoftonline.com/{settings.microsoft_tenant_id}"
    app = msal.ConfidentialClientApplication(
        settings.microsoft_client_id,
        authority=authority,
        client_credential=settings.microsoft_client_secret,
    )

    try:
        result = app.acquire_token_by_refresh_token(
            refresh_token,
            scopes=[
                "https://graph.microsoft.com/Mail.Read",
                "https://graph.microsoft.com/Calendars.Read",
                "https://graph.microsoft.com/User.Read",
            ],
        )

        if "error" in result:
            raise HTTPException(status_code=400, detail=result.get("error_description"))

        return AuthResponse(
            access_token=result["access_token"],
            refresh_token=result.get("refresh_token", refresh_token),
            expires_in=result["expires_in"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
