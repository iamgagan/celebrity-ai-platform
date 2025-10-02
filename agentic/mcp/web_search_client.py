"""
Web Search MCP Client
Provides access to current web information via search APIs
"""

import os
import aiohttp
from typing import List, Dict, Any
from datetime import datetime, timedelta


class WebSearchClient:
    """
    MCP Client for web search functionality
    Uses DuckDuckGo (free) as fallback, supports Brave/Google if API keys provided
    """

    def __init__(self):
        """Initialize web search client"""
        self.session = None
        self.brave_api_key = os.getenv("BRAVE_API_KEY")
        self.google_api_key = os.getenv("GOOGLE_API_KEY")
        self.google_cx = os.getenv("GOOGLE_CX")

        # Determine which search backend to use
        if self.brave_api_key:
            self.backend = "brave"
        elif self.google_api_key and self.google_cx:
            self.backend = "google"
        else:
            self.backend = "duckduckgo"  # Free fallback

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        return self.session

    async def search(
        self,
        query: str,
        max_results: int = 3,
        freshness: str = "30d"  # "24h", "7d", "30d", "all"
    ) -> List[Dict[str, Any]]:
        """
        Search the web for current information

        Args:
            query: Search query
            max_results: Maximum number of results
            freshness: How recent results should be

        Returns:
            List of search results with title, url, snippet, date
        """
        try:
            if self.backend == "brave":
                return await self._search_brave(query, max_results, freshness)
            elif self.backend == "google":
                return await self._search_google(query, max_results)
            else:
                return await self._search_duckduckgo(query, max_results)
        except Exception as e:
            print(f"⚠️  Web search error ({self.backend}): {e}")
            return []

    async def _search_brave(
        self,
        query: str,
        max_results: int,
        freshness: str
    ) -> List[Dict[str, Any]]:
        """Search using Brave Search API"""
        session = await self._get_session()

        url = "https://api.search.brave.com/res/v1/web/search"
        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.brave_api_key
        }
        params = {
            "q": query,
            "count": max_results,
            "freshness": freshness
        }

        async with session.get(url, headers=headers, params=params) as response:
            if response.status == 200:
                data = await response.json()
                results = []

                for item in data.get("web", {}).get("results", [])[:max_results]:
                    results.append({
                        "title": item.get("title", ""),
                        "url": item.get("url", ""),
                        "snippet": item.get("description", ""),
                        "source": "brave_search"
                    })

                return results

        return []

    async def _search_google(
        self,
        query: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """Search using Google Custom Search API"""
        session = await self._get_session()

        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": self.google_api_key,
            "cx": self.google_cx,
            "q": query,
            "num": max_results
        }

        async with session.get(url, params=params) as response:
            if response.status == 200:
                data = await response.json()
                results = []

                for item in data.get("items", [])[:max_results]:
                    results.append({
                        "title": item.get("title", ""),
                        "url": item.get("link", ""),
                        "snippet": item.get("snippet", ""),
                        "source": "google_search"
                    })

                return results

        return []

    async def _search_duckduckgo(
        self,
        query: str,
        max_results: int
    ) -> List[Dict[str, Any]]:
        """
        Search using DuckDuckGo Instant Answer API (free)
        Note: This is limited but requires no API key
        """
        session = await self._get_session()

        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1
        }

        try:
            async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=5)) as response:
                if response.status == 200:
                    data = await response.json()
                    results = []

                    # DuckDuckGo abstract
                    if data.get("AbstractText"):
                        results.append({
                            "title": data.get("Heading", query),
                            "url": data.get("AbstractURL", ""),
                            "snippet": data.get("AbstractText", ""),
                            "source": "duckduckgo"
                        })

                    # Related topics
                    for topic in data.get("RelatedTopics", [])[:max_results - len(results)]:
                        if isinstance(topic, dict) and "Text" in topic:
                            results.append({
                                "title": topic.get("FirstURL", "").split("/")[-1].replace("_", " "),
                                "url": topic.get("FirstURL", ""),
                                "snippet": topic.get("Text", ""),
                                "source": "duckduckgo"
                            })

                    return results[:max_results]

        except Exception as e:
            print(f"⚠️  DuckDuckGo search error: {e}")

        return []

    async def search_celebrity_recent(
        self,
        celebrity_name: str,
        topic: str,
        max_results: int = 2
    ) -> List[Dict[str, Any]]:
        """
        Search for recent content from a specific celebrity

        Args:
            celebrity_name: Name of the celebrity
            topic: Topic to search for
            max_results: Maximum results

        Returns:
            Recent content from celebrity
        """
        query = f"{celebrity_name} {topic}"
        return await self.search(query, max_results, freshness="30d")

    async def close(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
