"""
Agent Router - Selects appropriate celebrity agent for queries
Handles multi-agent coordination and query routing
"""

from typing import Dict, List, Optional, Tuple
from .base_agent import BaseAgent
import logging


class AgentRouter:
    """
    Routes queries to the most appropriate celebrity persona agent
    """
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.routing_history = []
        self.logger = logging.getLogger(__name__)
    
    def register_agent(self, agent_id: str, agent: BaseAgent) -> None:
        """Register a new celebrity agent"""
        self.agents[agent_id] = agent
        self.logger.info(f"Registered agent: {agent_id} ({agent.persona.name})")
    
    def unregister_agent(self, agent_id: str) -> None:
        """Remove an agent from the registry"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            self.logger.info(f"Unregistered agent: {agent_id}")
    
    def route_query(self, query: str, context: Optional[Dict] = None) -> Tuple[str, BaseAgent]:
        """
        Route query to most appropriate agent based on expertise matching
        Returns (agent_id, agent) tuple
        """
        if not self.agents:
            raise ValueError("No agents registered")
        
        # Calculate relevance scores for all agents
        agent_scores = []
        for agent_id, agent in self.agents.items():
            try:
                relevance_score = agent.get_expertise_relevance(query)
                agent_scores.append((agent_id, agent, relevance_score))
            except Exception as e:
                self.logger.warning(f"Error calculating relevance for {agent_id}: {e}")
                agent_scores.append((agent_id, agent, 0.0))
        
        # Sort by relevance score (highest first)
        agent_scores.sort(key=lambda x: x[2], reverse=True)
        
        # Select best agent
        best_agent_id, best_agent, best_score = agent_scores[0]
        
        # Log routing decision
        routing_info = {
            "query": query[:100] + "..." if len(query) > 100 else query,
            "selected_agent": best_agent_id,
            "selected_persona": best_agent.persona.name,
            "relevance_score": best_score,
            "all_scores": [(aid, score) for aid, _, score in agent_scores]
        }
        self.routing_history.append(routing_info)
        self.logger.info(f"Routed query to {best_agent_id} (score: {best_score:.3f})")
        
        return best_agent_id, best_agent
    
    def get_available_agents(self) -> Dict[str, Dict]:
        """Get information about all registered agents"""
        return {
            agent_id: agent.get_persona_info() 
            for agent_id, agent in self.agents.items()
        }
    
    def process_query(self, query: str, context: Optional[Dict] = None) -> Dict:
        """
        Full query processing pipeline:
        1. Route to appropriate agent
        2. Generate response
        3. Update agent memory
        4. Return structured response
        """
        try:
            # Route query
            agent_id, agent = self.route_query(query, context)
            
            # Generate response
            response = agent.generate_response(query, context)
            
            # Update agent memory
            interaction = {
                "query": query,
                "response": response,
                "context": context,
                "timestamp": None  # Would be set to current time
            }
            agent.update_memory(interaction)
            
            return {
                "success": True,
                "agent_id": agent_id,
                "persona_name": agent.persona.name,
                "response": response,
                "expertise_areas": agent.persona.expertise_areas
            }
            
        except Exception as e:
            self.logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": str(e),
                "response": "I apologize, but I encountered an error processing your request."
            }
    
    def get_routing_stats(self) -> Dict:
        """Get routing statistics and analytics"""
        if not self.routing_history:
            return {"total_queries": 0}
        
        agent_usage = {}
        for entry in self.routing_history:
            agent_id = entry["selected_agent"]
            agent_usage[agent_id] = agent_usage.get(agent_id, 0) + 1
        
        return {
            "total_queries": len(self.routing_history),
            "agent_usage": agent_usage,
            "most_used_agent": max(agent_usage, key=agent_usage.get) if agent_usage else None
        }