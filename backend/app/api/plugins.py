"""Plugin endpoints"""
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List

from app.plugins import plugin_registry

router = APIRouter()


class PluginInfo(BaseModel):
    """Plugin information model"""

    name: str
    description: str
    version: str


@router.get("/list", response_model=List[PluginInfo])
async def list_plugins():
    """List all registered plugins"""
    plugins = plugin_registry.get_all_plugins()
    return [
        PluginInfo(name=p.name, description=p.description, version=p.version)
        for p in plugins
    ]


@router.get("/{plugin_name}/data", response_model=Dict[str, Any])
async def get_plugin_data(plugin_name: str, authorization: str = Header(...)):
    """Get data from a specific plugin"""
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get plugin
        plugin = plugin_registry.get_plugin(plugin_name)
        if not plugin:
            raise HTTPException(status_code=404, detail=f"Plugin '{plugin_name}' not found")

        # Get plugin data
        data = await plugin.get_widget_data(token)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
