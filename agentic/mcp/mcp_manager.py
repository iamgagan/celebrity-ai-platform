"""
MCP Manager - Orchestrates all MCP connections and queries
Provides unified interface for accessing external context
"""

import os
import asyncio
from typing import Dict, List, Any, Optional
import aiohttp
from datetime import datetime


class MCPManager:
    """
    Manages connections to multiple MCP servers
    Provides unified interface for context retrieval
    """

    def __init__(self):
        """Initialize MCP Manager"""
        self.web_search_client = None
        self.newsletter_servers = {}
        self.memory_server = None
        self.enabled = True

        print("🔌 Initializing MCP Manager...")

    async def initialize(self):
        """Initialize all MCP connections"""
        try:
            # Initialize web search client
            from .web_search_client import WebSearchClient
            self.web_search_client = WebSearchClient()
            print("  ✅ Web Search MCP ready")

            # Initialize newsletter servers
            from .newsletter_server import NewsletterServer
            for celebrity in ["lenny_rachitsky", "paul_graham", "naval_ravikant"]:
                self.newsletter_servers[celebrity] = NewsletterServer(celebrity)
            print(f"  ✅ Newsletter MCP servers ready ({len(self.newsletter_servers)} celebrities)")

            # Initialize memory server
            from .memory_server import MemoryServer
            self.memory_server = MemoryServer()
            print("  ✅ Memory MCP server ready")

            print("✅ MCP Manager initialized successfully")

        except Exception as e:
            print(f"⚠️  MCP initialization failed (non-critical): {e}")
            self.enabled = False

    async def search_web(
        self,
        query: str,
        max_results: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Search the web for current information

        Args:
            query: Search query
            max_results: Maximum number of results

        Returns:
            List of search results with title, url, snippet
        """
        if not self.enabled or not self.web_search_client:
            return []

        try:
            results = await self.web_search_client.search(query, max_results)
            return results
        except Exception as e:
            print(f"⚠️  Web search error: {e}")
            return []

    async def search_newsletters(
        self,
        celebrity: str,
        query: str,
        max_results: int = 2
    ) -> List[Dict[str, Any]]:
        """
        Search celebrity's recent newsletters/content

        Args:
            celebrity: Celebrity ID (e.g., "lenny_rachitsky")
            query: Search query
            max_results: Maximum number of results

        Returns:
            List of newsletter excerpts
        """
        if not self.enabled:
            return []

        server = self.newsletter_servers.get(celebrity)
        if not server:
            return []

        try:
            results = await server.search(query, max_results)
            return results
        except Exception as e:
            print(f"⚠️  Newsletter search error for {celebrity}: {e}")
            return []

    async def store_insight(
        self,
        agents: List[str],
        topic: str,
        key_insight: str,
        conversation_id: str
    ) -> bool:
        """
        Store insight from multi-agent conversation

        Args:
            agents: List of agent IDs involved
            topic: Topic of discussion
            key_insight: The key insight to remember
            conversation_id: Session ID

        Returns:
            Success status
        """
        if not self.enabled or not self.memory_server:
            return False

        try:
            success = await self.memory_server.store_insight({
                "agents": agents,
                "topic": topic,
                "key_insight": key_insight,
                "conversation_id": conversation_id,
                "timestamp": datetime.now().isoformat()
            })
            return success
        except Exception as e:
            print(f"⚠️  Insight storage error: {e}")
            return False

    async def recall_insights(
        self,
        topic: str,
        max_results: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Recall relevant insights from past conversations

        Args:
            topic: Topic to search for
            max_results: Maximum number of insights

        Returns:
            List of relevant insights
        """
        if not self.enabled or not self.memory_server:
            return []

        try:
            insights = await self.memory_server.recall(topic, max_results)
            return insights
        except Exception as e:
            print(f"⚠️  Insight recall error: {e}")
            return []

    async def get_hybrid_context(
        self,
        celebrity: str,
        query: str,
        include_web: bool = True,
        include_newsletters: bool = True
    ) -> Dict[str, Any]:
        """
        Get hybrid context from multiple sources

        Args:
            celebrity: Celebrity ID
            query: Search query
            include_web: Include web search results
            include_newsletters: Include newsletter results

        Returns:
            Unified context dictionary
        """
        context = {
            "query": query,
            "celebrity": celebrity,
            "sources": []
        }

        # Parallel fetch from multiple sources
        tasks = []

        if include_web:
            tasks.append(self.search_web(query, max_results=2))

        if include_newsletters:
            tasks.append(self.search_newsletters(celebrity, query, max_results=2))

        # Execute in parallel
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)

            if include_web and len(results) > 0 and not isinstance(results[0], Exception):
                context["sources"].extend([
                    {"type": "web", "data": r} for r in results[0]
                ])

            if include_newsletters and len(results) > 1 and not isinstance(results[1], Exception):
                context["sources"].extend([
                    {"type": "newsletter", "data": r} for r in results[1]
                ])

        return context

    def is_enabled(self) -> bool:
        """Check if MCP is enabled and functional"""
        return self.enabled

    async def close(self):
        """Cleanup MCP connections"""
        if self.web_search_client:
            await self.web_search_client.close()

        for server in self.newsletter_servers.values():
            await server.close()

        if self.memory_server:
            await self.memory_server.close()

        print("🔌 MCP connections closed")
