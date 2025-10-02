"""
Model Context Protocol (MCP) Integration
Provides dynamic context from external sources
"""

from .mcp_manager import MCPManager
from .web_search_client import WebSearchClient
from .newsletter_server import NewsletterServer
from .memory_server import MemoryServer

__all__ = [
    "MCPManager",
    "WebSearchClient",
    "NewsletterServer",
    "MemoryServer"
]
