"""MCP Client for Outlook integration"""
import asyncio
from typing import Any, Dict, List
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPClient:
    """Client for connecting to MCP servers"""

    def __init__(self, server_path: str):
        self.server_path = server_path
        self.session: ClientSession | None = None

    async def connect(self):
        """Connect to the MCP server"""
        if self.session is None:
            server_params = StdioServerParameters(
                command="node",
                args=[self.server_path],
            )

            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    self.session = session
                    await session.initialize()

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """Call a tool on the MCP server"""
        if self.session is None:
            await self.connect()

        if self.session is None:
            raise Exception("Failed to connect to MCP server")

        result = await self.session.call_tool(tool_name, arguments)
        return result

    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools on the MCP server"""
        if self.session is None:
            await self.connect()

        if self.session is None:
            raise Exception("Failed to connect to MCP server")

        tools = await self.session.list_tools()
        return tools
