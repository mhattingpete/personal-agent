"""Plugin system for extending the Personal Agent"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List


class Plugin(ABC):
    """Base class for all plugins"""

    @property
    @abstractmethod
    def name(self) -> str:
        """Plugin name"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Plugin description"""
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        """Plugin version"""
        pass

    @abstractmethod
    async def initialize(self) -> None:
        """Initialize the plugin"""
        pass

    @abstractmethod
    async def get_widget_data(self, access_token: str) -> Dict[str, Any]:
        """Get data for the widget dashboard"""
        pass


class PluginRegistry:
    """Registry for managing plugins"""

    def __init__(self):
        self.plugins: Dict[str, Plugin] = {}

    def register(self, plugin: Plugin) -> None:
        """Register a plugin"""
        self.plugins[plugin.name] = plugin

    def unregister(self, plugin_name: str) -> None:
        """Unregister a plugin"""
        if plugin_name in self.plugins:
            del self.plugins[plugin_name]

    def get_plugin(self, plugin_name: str) -> Plugin | None:
        """Get a plugin by name"""
        return self.plugins.get(plugin_name)

    def get_all_plugins(self) -> List[Plugin]:
        """Get all registered plugins"""
        return list(self.plugins.values())

    async def initialize_all(self) -> None:
        """Initialize all registered plugins"""
        for plugin in self.plugins.values():
            await plugin.initialize()


# Global plugin registry
plugin_registry = PluginRegistry()
