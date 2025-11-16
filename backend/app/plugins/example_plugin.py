"""Example plugin to demonstrate the plugin system"""
from typing import Any, Dict
from app.plugins import Plugin


class ExamplePlugin(Plugin):
    """Example plugin that provides a simple widget"""

    @property
    def name(self) -> str:
        return "example"

    @property
    def description(self) -> str:
        return "An example plugin demonstrating the plugin system"

    @property
    def version(self) -> str:
        return "0.1.0"

    async def initialize(self) -> None:
        """Initialize the plugin"""
        print(f"Initializing {self.name} plugin v{self.version}")

    async def get_widget_data(self, access_token: str) -> Dict[str, Any]:
        """Get data for the example widget"""
        return {
            "title": "Example Widget",
            "message": "This is an example plugin!",
            "timestamp": "2024-01-01T00:00:00Z",
            "data": {"count": 42, "status": "active"},
        }
