#!/usr/bin/env python3
"""
MCP (Model Context Protocol) Manager - v2
Handles MCP server connections and tool integration using langchain-mcp-adapters.
"""

import logging
from typing import Dict, List, Any, Optional

from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

logger = logging.getLogger(__name__)


class MCPManager:
    """
    Manages MCP server connections and tools using the official
    langchain-mcp-adapters library.
    """

    def __init__(self):
        self.client: Optional[MultiServerMCPClient] = None
        self._server_configs: Dict[str, Dict[str, Any]] = {}
        self.mcp_tools: List[BaseTool] = []

    def is_connected(self, server_id: str) -> bool:
        """Check if a specific server is connected."""
        return server_id in self._server_configs

    async def connect_server(self, server_id: str, server_config: Dict[str, Any]) -> bool:
        """
        Connects to a single MCP server by rebuilding the client with all servers.
        """
        if self.is_connected(server_id):
            logger.warning(f"Server '{server_id}' is already connected.")
            return True

        try:
            logger.info(f"Connecting to MCP server: {server_id}...")

            # Add the new server to our configs
            self._server_configs[server_id] = server_config

            # Recreate the client with all current servers
            await self._rebuild_client()

            logger.info(f"Successfully connected to {server_id}.")
            return True

        except Exception as e:
            logger.error(f"Error connecting to MCP server {server_id}: {e}", exc_info=True)
            # Remove the server config if connection failed
            if server_id in self._server_configs:
                del self._server_configs[server_id]
            return False

    async def disconnect_server(self, server_id: str) -> bool:
        """
        Disconnects from an MCP server by rebuilding the client without it.
        """
        if not self.is_connected(server_id):
            logger.warning(f"Server '{server_id}' is not connected.")
            return True

        try:
            logger.info(f"Disconnecting from MCP server: {server_id}...")

            # Remove the server from our configs
            del self._server_configs[server_id]

            # Recreate the client without this server
            await self._rebuild_client()

            logger.info(f"Successfully disconnected from {server_id}.")
            return True

        except Exception as e:
            logger.error(f"Error disconnecting from server {server_id}: {e}", exc_info=True)
            return False

    async def _rebuild_client(self) -> None:
        """
        Rebuilds the MCP client with the current server configurations.
        """
        try:
            # Close existing client if it exists
            if self.client:
                try:
                    # The library doesn't expose a close method, so we just replace it
                    pass
                except Exception as e:
                    logger.debug(f"Error closing existing client: {e}")

            self.client = None
            self.mcp_tools = []

            if not self._server_configs:
                logger.info("No servers configured, client cleared.")
                return

            # Create new client with all current servers
            logger.info(f"Rebuilding MCP client with {len(self._server_configs)} servers...")
            self.client = MultiServerMCPClient(self._server_configs.copy())

            # Get all tools from all servers
            tools = await self.client.get_tools()
            self.mcp_tools = tools or []

            logger.info(f"MCP client rebuilt successfully with {len(self.mcp_tools)} tools from {len(self._server_configs)} servers.")

        except Exception as e:
            logger.error(f"Error rebuilding MCP client: {e}", exc_info=True)
            # Reset state on error
            self.client = None
            self.mcp_tools = []
            raise

    def get_connected_tools(self) -> List[BaseTool]:
        """
        Returns all tools from all currently connected MCP servers.
        """
        return self.mcp_tools.copy()

    def get_connected_servers(self) -> List[str]:
        """
        Returns a list of currently connected server IDs.
        """
        return list(self._server_configs.keys())

    async def refresh_tools(self) -> None:
        """
        Refresh tools from all connected servers.
        """
        if self.client and self._server_configs:
            try:
                logger.info("Refreshing MCP tools...")
                tools = await self.client.get_tools()
                self.mcp_tools = tools or []
                logger.info(f"Refreshed {len(self.mcp_tools)} MCP tools.")
            except Exception as e:
                logger.error(f"Error refreshing MCP tools: {e}", exc_info=True)

# Note: The server list and connection logic will now be managed
# primarily in web_dashboard.py, which will call these methods.
# This class is now a lightweight manager for the client and tools.
