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
async def get_plugin_data(
    plugin_name: str,
    authorization: str = Header(...),
    force_refresh: bool = False
):
    """Get data from a specific plugin

    Args:
        plugin_name: Name of the plugin
        authorization: Bearer token
        force_refresh: If True, bypass cache and fetch fresh data
    """
    try:
        # Extract token from Authorization header
        token = authorization.replace("Bearer ", "")

        # Get plugin
        plugin = plugin_registry.get_plugin(plugin_name)
        if not plugin:
            raise HTTPException(status_code=404, detail=f"Plugin '{plugin_name}' not found")

        # Get plugin data (pass force_refresh if supported)
        if hasattr(plugin, 'get_widget_data_with_options'):
            data = await plugin.get_widget_data_with_options(token, force_refresh=force_refresh)
        else:
            # For backwards compatibility, try to pass force_refresh to get_widget_data
            import inspect
            sig = inspect.signature(plugin.get_widget_data)
            if 'force_refresh' in sig.parameters:
                data = await plugin.get_widget_data(token, force_refresh=force_refresh)
            else:
                data = await plugin.get_widget_data(token)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
