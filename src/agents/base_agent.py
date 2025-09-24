"""
Base Agent Class for Celebrity Persona System
Provides common reasoning, memory, and interaction capabilities
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json
from datetime import datetime


@dataclass
class AgentMemory:
    """Memory structure for agent interactions"""
    short_term: List[Dict[str, Any]]  # Recent conversations
    long_term: Dict[str, Any]  # Persistent knowledge and patterns
    context: Dict[str, Any]  # Current conversation context


@dataclass
class PersonaProfile:
    """Celebrity persona profile structure"""
    name: str
    expertise_areas: List[str]
    speaking_style: Dict[str, Any]
    core_values: List[str]
    knowledge_base_paths: List[str]
    behavioral_patterns: Dict[str, Any]


class BaseAgent(ABC):
    """
    Abstract base class for all celebrity persona agents
    """
    
    def __init__(self, persona_profile: PersonaProfile):
        self.persona = persona_profile
        self.memory = AgentMemory(
            short_term=[],
            long_term={},
            context={}
        )
        self.interaction_history = []
    
    @abstractmethod
    def generate_response(self, query: str, context: Optional[Dict] = None) -> str:
        """Generate a response in the celebrity's style"""
        pass
    
    @abstractmethod
    def update_memory(self, interaction: Dict[str, Any]) -> None:
        """Update agent memory with new interaction"""
        pass
    
    def get_expertise_relevance(self, query: str) -> float:
        """Calculate how relevant this agent is for the given query"""
        # Implementation would use NLP to match query against expertise areas
        pass
    
    def load_knowledge_base(self) -> None:
        """Load celebrity-specific knowledge base"""
        # Implementation would load from configured sources
        pass
    
    def get_persona_info(self) -> Dict[str, Any]:
        """Return persona information"""
        return {
            "name": self.persona.name,
            "expertise_areas": self.persona.expertise_areas,
            "core_values": self.persona.core_values
        }