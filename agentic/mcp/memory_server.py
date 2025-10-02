"""
Memory MCP Server
Stores and recalls insights from multi-agent conversations
"""

import os
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path


class MemoryServer:
    """
    MCP Server for cross-conversation memory
    Stores insights from panel discussions for future recall
    """

    def __init__(self, storage_path: str = "data/mcp_memory"):
        """
        Initialize memory server

        Args:
            storage_path: Path to store memory files
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.insights_file = self.storage_path / "insights.json"
        self.insights = self._load_insights()

    def _load_insights(self) -> List[Dict[str, Any]]:
        """Load insights from disk"""
        if self.insights_file.exists():
            try:
                with open(self.insights_file, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"⚠️  Error loading insights: {e}")
                return []
        return []

    def _save_insights(self):
        """Save insights to disk"""
        try:
            with open(self.insights_file, "w") as f:
                json.dump(self.insights, f, indent=2)
        except Exception as e:
            print(f"⚠️  Error saving insights: {e}")

    async def store_insight(
        self,
        insight: Dict[str, Any]
    ) -> bool:
        """
        Store a new insight from conversation

        Args:
            insight: Insight dictionary with keys:
                - agents: List of agent IDs
                - topic: Topic of discussion
                - key_insight: The insight text
                - conversation_id: Session ID
                - timestamp: ISO timestamp

        Returns:
            Success status
        """
        try:
            # Add unique ID
            insight["id"] = f"insight_{len(self.insights)}_{datetime.now().timestamp()}"

            # Add to memory
            self.insights.append(insight)

            # Save to disk
            self._save_insights()

            print(f"💾 Stored insight: {insight['topic']}")
            return True

        except Exception as e:
            print(f"⚠️  Error storing insight: {e}")
            return False

    async def recall(
        self,
        topic: str,
        max_results: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Recall relevant insights for a topic

        Args:
            topic: Topic to search for
            max_results: Maximum results to return

        Returns:
            List of relevant insights
        """
        if not self.insights:
            return []

        # Simple keyword matching (in production, use semantic search)
        topic_lower = topic.lower()
        relevant = []

        for insight in self.insights:
            insight_topic = insight.get("topic", "").lower()
            insight_text = insight.get("key_insight", "").lower()

            if topic_lower in insight_topic or topic_lower in insight_text:
                relevant.append(insight)

            if len(relevant) >= max_results:
                break

        return relevant[:max_results]

    async def get_all_insights(
        self,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get all insights (most recent first)

        Args:
            limit: Maximum number of insights

        Returns:
            List of insights
        """
        # Sort by timestamp (most recent first)
        sorted_insights = sorted(
            self.insights,
            key=lambda x: x.get("timestamp", ""),
            reverse=True
        )

        return sorted_insights[:limit]

    async def get_insights_by_agents(
        self,
        agents: List[str],
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get insights from specific agent combinations

        Args:
            agents: List of agent IDs
            max_results: Maximum results

        Returns:
            Insights involving these agents
        """
        matching = []

        for insight in self.insights:
            insight_agents = set(insight.get("agents", []))
            query_agents = set(agents)

            # Check if query agents are subset of insight agents
            if query_agents.issubset(insight_agents):
                matching.append(insight)

            if len(matching) >= max_results:
                break

        return matching[:max_results]

    async def get_stats(self) -> Dict[str, Any]:
        """
        Get memory statistics

        Returns:
            Statistics about stored insights
        """
        if not self.insights:
            return {
                "total_insights": 0,
                "unique_topics": 0,
                "agent_participation": {}
            }

        # Count unique topics
        topics = set()
        agent_counts = {}

        for insight in self.insights:
            topic = insight.get("topic", "")
            if topic:
                topics.add(topic.lower())

            for agent in insight.get("agents", []):
                agent_counts[agent] = agent_counts.get(agent, 0) + 1

        return {
            "total_insights": len(self.insights),
            "unique_topics": len(topics),
            "agent_participation": agent_counts,
            "most_recent": self.insights[-1] if self.insights else None
        }

    async def close(self):
        """Cleanup (save any pending data)"""
        self._save_insights()
