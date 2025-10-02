"""
Newsletter MCP Server
Provides access to celebrity newsletters and recent content
"""

import os
import aiohttp
import feedparser
from typing import List, Dict, Any
from datetime import datetime, timedelta
import asyncio


class NewsletterServer:
    """
    MCP Server for celebrity newsletter/content access
    Provides recent writings from each celebrity
    """

    # Newsletter/RSS feed URLs for each celebrity
    FEED_URLS = {
        "lenny_rachitsky": "https://www.lennysnewsletter.com/feed",
        "paul_graham": "http://www.aaronsw.com/2002/feeds/pgessays.rss",  # PG essays feed
        "naval_ravikant": None  # Naval doesn't have RSS, we'll use web scraping fallback
    }

    def __init__(self, celebrity: str):
        """
        Initialize newsletter server for celebrity

        Args:
            celebrity: Celebrity ID (e.g., "lenny_rachitsky")
        """
        self.celebrity = celebrity
        self.feed_url = self.FEED_URLS.get(celebrity)
        self.session = None
        self.cache = []
        self.cache_time = None
        self.cache_ttl = 3600  # 1 hour cache

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if not self.session:
            self.session = aiohttp.ClientSession()
        return self.session

    async def _fetch_feed(self) -> List[Dict[str, Any]]:
        """Fetch and parse RSS/Atom feed"""
        if not self.feed_url:
            return []

        try:
            # Use feedparser with async support
            loop = asyncio.get_event_loop()
            feed = await loop.run_in_executor(None, feedparser.parse, self.feed_url)

            articles = []
            for entry in feed.entries[:20]:  # Last 20 articles
                articles.append({
                    "title": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", entry.get("description", ""))[:500],
                    "published": entry.get("published", entry.get("updated", "")),
                    "source": f"{self.celebrity}_newsletter"
                })

            return articles

        except Exception as e:
            print(f"⚠️  Error fetching feed for {self.celebrity}: {e}")
            return []

    async def _fetch_naval_content(self) -> List[Dict[str, Any]]:
        """
        Fetch Naval's recent content from various sources
        Since Naval doesn't have a newsletter RSS, we aggregate from web
        """
        session = await self._get_session()
        articles = []

        try:
            # Naval Almanack has some structured content
            url = "https://www.navalmanack.com/"
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=5)) as response:
                if response.status == 200:
                    # In production, would parse HTML for recent content
                    # For now, return placeholder
                    articles.append({
                        "title": "Naval Ravikant's Almanack",
                        "url": "https://www.navalmanack.com/",
                        "summary": "Collection of Naval's wisdom on wealth and happiness",
                        "published": datetime.now().isoformat(),
                        "source": "naval_web"
                    })

        except Exception as e:
            print(f"⚠️  Error fetching Naval content: {e}")

        return articles

    async def _get_articles(self) -> List[Dict[str, Any]]:
        """Get articles with caching"""
        # Check cache
        if self.cache and self.cache_time:
            if (datetime.now() - self.cache_time).seconds < self.cache_ttl:
                return self.cache

        # Fetch fresh content
        if self.celebrity == "naval_ravikant":
            articles = await self._fetch_naval_content()
        else:
            articles = await self._fetch_feed()

        # Update cache
        self.cache = articles
        self.cache_time = datetime.now()

        return articles

    async def search(
        self,
        query: str,
        max_results: int = 2
    ) -> List[Dict[str, Any]]:
        """
        Search newsletter content for query

        Args:
            query: Search query
            max_results: Maximum results to return

        Returns:
            Relevant newsletter excerpts
        """
        articles = await self._get_articles()

        # Simple keyword matching (in production, use semantic search)
        query_lower = query.lower()
        results = []

        for article in articles:
            title_lower = article.get("title", "").lower()
            summary_lower = article.get("summary", "").lower()

            if query_lower in title_lower or query_lower in summary_lower:
                results.append(article)

            if len(results) >= max_results:
                break

        return results[:max_results]

    async def get_recent(
        self,
        days: int = 30,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get recent newsletters

        Args:
            days: How many days back to look
            max_results: Maximum results

        Returns:
            Recent newsletters
        """
        articles = await self._get_articles()

        # Filter by date (if available)
        cutoff = datetime.now() - timedelta(days=days)
        recent = []

        for article in articles:
            pub_date = article.get("published")
            if pub_date:
                try:
                    # Parse date
                    article_date = datetime.fromisoformat(pub_date.replace("Z", "+00:00"))
                    if article_date >= cutoff:
                        recent.append(article)
                except:
                    # If date parsing fails, include anyway
                    recent.append(article)
            else:
                recent.append(article)

            if len(recent) >= max_results:
                break

        return recent[:max_results]

    async def close(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
