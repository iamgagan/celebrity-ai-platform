"""
Memory Management System
Handles short-term (conversation) and long-term (user profile) memory
"""

import os
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class ConversationMemory:
    """Short-term memory for current conversation"""
    session_id: str
    user_id: str
    messages: List[Dict[str, str]]
    context: Dict[str, Any]
    started_at: str
    last_updated: str


@dataclass
class UserProfile:
    """Long-term memory about a user"""
    user_id: str
    total_conversations: int
    topics_discussed: List[str]
    preferred_agents: Dict[str, int]  # agent_id -> usage count
    key_insights: List[Dict[str, Any]]
    business_context: Dict[str, Any]
    created_at: str
    last_seen: str


class MemoryManager:
    """
    Manages conversation and user memory
    Uses simple JSON file storage (can be upgraded to PostgreSQL later)
    """

    def __init__(self, storage_dir: str = "data/memory"):
        """
        Initialize memory manager

        Args:
            storage_dir: Directory to store memory files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.sessions_dir = self.storage_dir / "sessions"
        self.profiles_dir = self.storage_dir / "profiles"

        self.sessions_dir.mkdir(exist_ok=True)
        self.profiles_dir.mkdir(exist_ok=True)

        print(f"✅ MemoryManager initialized (storage: {storage_dir})")

    # === Short-term (Session) Memory ===

    def save_session(self, memory: ConversationMemory) -> None:
        """Save conversation session"""
        session_file = self.sessions_dir / f"{memory.session_id}.json"
        memory.last_updated = datetime.now().isoformat()

        with open(session_file, 'w') as f:
            json.dump(asdict(memory), f, indent=2)

    def load_session(self, session_id: str) -> Optional[ConversationMemory]:
        """Load conversation session"""
        session_file = self.sessions_dir / f"{session_id}.json"

        if not session_file.exists():
            return None

        with open(session_file, 'r') as f:
            data = json.load(f)
            return ConversationMemory(**data)

    def create_session(
        self,
        session_id: str,
        user_id: str,
        initial_context: Optional[Dict[str, Any]] = None
    ) -> ConversationMemory:
        """Create new conversation session"""
        memory = ConversationMemory(
            session_id=session_id,
            user_id=user_id,
            messages=[],
            context=initial_context or {},
            started_at=datetime.now().isoformat(),
            last_updated=datetime.now().isoformat()
        )
        self.save_session(memory)
        return memory

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add message to conversation"""
        memory = self.load_session(session_id)
        if not memory:
            raise ValueError(f"Session not found: {session_id}")

        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        if metadata:
            message["metadata"] = metadata

        memory.messages.append(message)
        self.save_session(memory)

    def get_conversation_history(
        self,
        session_id: str,
        last_n: Optional[int] = None
    ) -> List[Dict[str, str]]:
        """Get conversation history"""
        memory = self.load_session(session_id)
        if not memory:
            return []

        messages = memory.messages
        if last_n:
            messages = messages[-last_n:]

        return messages

    # === Long-term (User Profile) Memory ===

    def save_profile(self, profile: UserProfile) -> None:
        """Save user profile"""
        profile_file = self.profiles_dir / f"{profile.user_id}.json"
        profile.last_seen = datetime.now().isoformat()

        with open(profile_file, 'w') as f:
            json.dump(asdict(profile), f, indent=2)

    def load_profile(self, user_id: str) -> Optional[UserProfile]:
        """Load user profile"""
        profile_file = self.profiles_dir / f"{user_id}.json"

        if not profile_file.exists():
            return None

        with open(profile_file, 'r') as f:
            data = json.load(f)
            return UserProfile(**data)

    def create_profile(self, user_id: str) -> UserProfile:
        """Create new user profile"""
        profile = UserProfile(
            user_id=user_id,
            total_conversations=0,
            topics_discussed=[],
            preferred_agents={},
            key_insights=[],
            business_context={},
            created_at=datetime.now().isoformat(),
            last_seen=datetime.now().isoformat()
        )
        self.save_profile(profile)
        return profile

    def get_or_create_profile(self, user_id: str) -> UserProfile:
        """Get existing profile or create new one"""
        profile = self.load_profile(user_id)
        if not profile:
            profile = self.create_profile(user_id)
        return profile

    def update_profile(
        self,
        user_id: str,
        **updates
    ) -> UserProfile:
        """Update user profile"""
        profile = self.get_or_create_profile(user_id)

        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

        self.save_profile(profile)
        return profile

    def increment_agent_usage(self, user_id: str, agent_id: str) -> None:
        """Track which agents user interacts with"""
        profile = self.get_or_create_profile(user_id)

        if agent_id in profile.preferred_agents:
            profile.preferred_agents[agent_id] += 1
        else:
            profile.preferred_agents[agent_id] = 1

        self.save_profile(profile)

    def add_key_insight(
        self,
        user_id: str,
        insight: str,
        context: Optional[Dict[str, Any]] = None
    ) -> None:
        """Save important insight from conversation"""
        profile = self.get_or_create_profile(user_id)

        profile.key_insights.append({
            "insight": insight,
            "context": context or {},
            "timestamp": datetime.now().isoformat()
        })

        # Keep only last 20 insights
        profile.key_insights = profile.key_insights[-20:]

        self.save_profile(profile)

    def track_topic(self, user_id: str, topic: str) -> None:
        """Track topics discussed"""
        profile = self.get_or_create_profile(user_id)

        if topic not in profile.topics_discussed:
            profile.topics_discussed.append(topic)

        self.save_profile(profile)

    # === Analytics ===

    def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get user interaction statistics"""
        profile = self.load_profile(user_id)
        if not profile:
            return {}

        # Get all sessions for this user
        session_count = sum(
            1 for f in self.sessions_dir.glob(f"*_{user_id}.json")
        )

        # Find most used agent
        most_used_agent = None
        if profile.preferred_agents:
            most_used_agent = max(
                profile.preferred_agents.items(),
                key=lambda x: x[1]
            )[0]

        return {
            "user_id": user_id,
            "total_sessions": session_count,
            "total_conversations": profile.total_conversations,
            "topics_discussed": len(profile.topics_discussed),
            "most_used_agent": most_used_agent,
            "key_insights_count": len(profile.key_insights),
            "member_since": profile.created_at,
            "last_seen": profile.last_seen
        }


if __name__ == "__main__":
    """Test memory manager"""

    # Initialize
    memory_mgr = MemoryManager()

    # Create session
    print("\n🧪 Creating session...")
    session = memory_mgr.create_session(
        session_id="test_session_123",
        user_id="user_abc",
        initial_context={"industry": "SaaS", "role": "Product Manager"}
    )
    print(f"✅ Session created: {session.session_id}")

    # Add messages
    print("\n💬 Adding messages...")
    memory_mgr.add_message(
        session_id="test_session_123",
        role="user",
        content="How do I measure product-market fit?"
    )
    memory_mgr.add_message(
        session_id="test_session_123",
        role="assistant",
        content="Great question! PMF is measured by...",
        metadata={"agent": "lenny_rachitsky"}
    )

    # Get history
    history = memory_mgr.get_conversation_history("test_session_123")
    print(f"✅ Conversation has {len(history)} messages")

    # Track user
    print("\n👤 Tracking user profile...")
    memory_mgr.increment_agent_usage("user_abc", "lenny_rachitsky")
    memory_mgr.track_topic("user_abc", "product-market fit")
    memory_mgr.add_key_insight(
        "user_abc",
        "User is focused on measuring PMF for their SaaS product"
    )

    # Get stats
    stats = memory_mgr.get_user_stats("user_abc")
    print(f"✅ User stats: {stats}")
