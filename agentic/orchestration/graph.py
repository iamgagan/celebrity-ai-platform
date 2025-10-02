"""
LangGraph Workflow for Celebrity AI System
Orchestrates routing, agent execution, and multi-agent collaboration
"""

import os
import sys
from typing import Dict, List, Any, Optional
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from sentence_transformers import SentenceTransformer
import numpy as np
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from orchestration.state import ConversationState, create_initial_state
from agents.celebrity_agent import (
    create_celebrity_agent,
    LENNY_PERSONA,
    PAUL_PERSONA,
    NAVAL_PERSONA,
    AgentDependencies
)


class CelebrityOrchestrator:
    """
    LangGraph-based orchestrator for celebrity agents
    Handles routing, execution, and multi-agent collaboration
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize orchestrator with celebrity agents

        Args:
            api_key: OpenAI API key
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")

        # Create celebrity agents
        print("🚀 Initializing Celebrity Orchestrator...")

        self.agents = {}
        self.vector_rags = {}
        self.mcp_manager = None

        # Initialize MCP Manager
        try:
            # Import from our custom MCP module
            import importlib.util
            mcp_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "mcp", "mcp_manager.py")
            spec = importlib.util.spec_from_file_location("mcp_manager_module", mcp_path)
            mcp_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mcp_module)
            self.mcp_manager = mcp_module.MCPManager()
            print("🔌 MCP Manager created (will initialize async)")
        except Exception as e:
            print(f"⚠️  MCP Manager unavailable (non-critical): {e}")
            self.mcp_manager = None

        # Initialize embedding model for semantic routing
        print("📊 Loading embedding model for smart routing...")
        try:
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2', local_files_only=True)
        except Exception:
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2', use_auth_token=False)

        # Pre-compute expertise embeddings for fast routing
        self.expertise_embeddings = {}

        # Initialize each celebrity agent
        for persona in [LENNY_PERSONA, PAUL_PERSONA, NAVAL_PERSONA]:
            agent, vector_rag = create_celebrity_agent(persona, self.api_key)
            agent_id = persona.collection_name
            self.agents[agent_id] = {
                "agent": agent,
                "persona": persona
            }
            self.vector_rags[agent_id] = vector_rag

            # Pre-compute expertise embedding for this agent
            expertise_text = f"{persona.name}. {persona.title}. Expertise: {', '.join(persona.expertise)}. Style: {persona.response_style}"
            self.expertise_embeddings[agent_id] = self.embedder.encode(expertise_text, convert_to_numpy=True)

        print("✅ Expertise embeddings computed for smart routing")

        # Create LangGraph workflow
        self.workflow = self._build_graph()
        self.memory = MemorySaver()  # In-memory checkpointing
        self.app = self.workflow.compile(checkpointer=self.memory)

        print(f"✅ Orchestrator ready with {len(self.agents)} celebrity agents")

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        graph = StateGraph(ConversationState)

        # Add nodes
        graph.add_node("router", self._route_to_agent)
        graph.add_node("execute_single", self._execute_single_agent)
        graph.add_node("execute_panel", self._execute_panel)
        graph.add_node("execute_debate", self._execute_debate)
        graph.add_node("synthesize", self._synthesize_response)

        # Define edges
        graph.set_entry_point("router")

        # Conditional routing from router
        graph.add_conditional_edges(
            "router",
            self._routing_decision,
            {
                "single": "execute_single",
                "panel": "execute_panel",
                "debate": "execute_debate"
            }
        )

        # Single agent execution goes to synthesize
        graph.add_edge("execute_single", "synthesize")
        graph.add_edge("execute_panel", "synthesize")
        graph.add_edge("execute_debate", "synthesize")

        # Synthesize is the end
        graph.add_edge("synthesize", END)

        return graph

    async def _route_to_agent(self, state: ConversationState) -> ConversationState:
        """
        Route query to appropriate celebrity agent using semantic similarity

        Uses embedding-based semantic matching for intelligent routing
        """
        query = state["user_query"]

        # Embed the query
        query_embedding = self.embedder.encode(query, convert_to_numpy=True)

        # Compute cosine similarity with each agent's expertise
        scores = {}
        for agent_id, expertise_embedding in self.expertise_embeddings.items():
            # Cosine similarity
            similarity = np.dot(query_embedding, expertise_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(expertise_embedding)
            )
            scores[agent_id] = float(similarity)

        # Select best agent
        best_agent = max(scores.items(), key=lambda x: x[1])

        # Determine collaboration mode
        # Check if user explicitly set a mode in initial state
        collaboration_mode = state.get("collaboration_mode", "single")

        # Only auto-detect if mode is still "single" (default)
        if collaboration_mode == "single":
            query_lower = query.lower()

            # Check for explicit collaboration keywords in query
            if "debate" in query_lower or "argue" in query_lower or "disagree" in query_lower:
                collaboration_mode = "debate"
            elif "panel" in query_lower or "everyone" in query_lower or "all of you" in query_lower:
                collaboration_mode = "panel"
            else:
                # Auto-trigger panel mode if multiple agents have high scores
                high_scoring_agents = [
                    agent_id for agent_id, score in scores.items()
                    if score > 0.65  # Threshold for "high confidence"
                ]
                if len(high_scoring_agents) > 1:
                    collaboration_mode = "panel"
                    print(f"🎭 Auto-triggering panel mode: {len(high_scoring_agents)} agents have high relevance")
        else:
            # User manually selected a mode
            print(f"🎯 Using user-selected collaboration mode: {collaboration_mode}")

        # Format scores for display (round to 2 decimal places)
        formatted_scores = {k: round(v, 3) for k, v in scores.items()}

        return {
            **state,
            "routing_scores": formatted_scores,
            "selected_agent": best_agent[0],
            "routing_reason": f"Semantic similarity match (confidence: {best_agent[1]:.2%})",
            "collaboration_mode": collaboration_mode,
            "next_action": collaboration_mode
        }

    def _routing_decision(self, state: ConversationState) -> str:
        """Decide which execution path to take"""
        return state["collaboration_mode"]

    async def _execute_single_agent(self, state: ConversationState) -> ConversationState:
        """Execute single celebrity agent"""
        agent_id = state["selected_agent"]
        agent_info = self.agents[agent_id]

        # Create dependencies
        deps = AgentDependencies(
            vector_rag=self.vector_rags[agent_id],
            persona=agent_info["persona"],
            conversation_history=state["conversation_history"],
            mcp_manager=self.mcp_manager
        )

        # Run agent
        result = await agent_info["agent"].run(
            state["user_query"],
            deps=deps
        )

        return {
            **state,
            "current_response": result.data,
            "messages": state["messages"] + [{
                "role": "assistant",
                "content": result.data,
                "agent": agent_id
            }]
        }

    async def _execute_panel(self, state: ConversationState) -> ConversationState:
        """
        Execute collaborative panel discussion
        Each agent builds on previous responses
        """
        query = state["user_query"]
        panel_responses = []

        # Get all agents
        agent_ids = list(self.agents.keys())

        context_so_far = ""

        for i, agent_id in enumerate(agent_ids):
            agent_info = self.agents[agent_id]
            persona = agent_info["persona"]

            # Build collaborative prompt
            if i == 0:
                prompt = f"You are {persona.name} starting a collaborative discussion on: {query}\n\nGive your expert perspective."
            else:
                prompt = f"You are {persona.name} joining a discussion.\n\nPrevious insights:\n{context_so_far}\n\nQuestion: {query}\n\nAdd your unique perspective that complements what's been shared."

            # Create dependencies
            deps = AgentDependencies(
                vector_rag=self.vector_rags[agent_id],
                persona=persona,
                conversation_history=state["conversation_history"],
                mcp_manager=self.mcp_manager
            )

            # Run agent
            result = await agent_info["agent"].run(prompt, deps=deps)

            response_text = result.data
            panel_responses.append({
                "agent": agent_id,
                "agent_name": persona.name,
                "response": response_text
            })

            # Update context
            context_so_far += f"\n\n**{persona.name}:** {response_text[:200]}..."

        return {
            **state,
            "panel_responses": panel_responses,
            "panel_participants": agent_ids
        }

    async def _execute_debate(self, state: ConversationState) -> ConversationState:
        """
        Execute debate between agents
        Agents take positions and counter-argue
        """
        query = state["user_query"]
        panel_responses = []

        agent_ids = list(self.agents.keys())[:2]  # Use first 2 agents for debate

        # Round 1: Initial positions
        initial_positions = []
        for agent_id in agent_ids:
            agent_info = self.agents[agent_id]
            persona = agent_info["persona"]

            prompt = f"You are {persona.name} in a debate about: {query}\n\nTake a clear position and defend it with your expertise."

            deps = AgentDependencies(
                vector_rag=self.vector_rags[agent_id],
                persona=persona,
                conversation_history=state["conversation_history"],
                mcp_manager=self.mcp_manager
            )

            result = await agent_info["agent"].run(prompt, deps=deps)

            initial_positions.append({
                "agent": agent_id,
                "agent_name": persona.name,
                "position": result.data
            })

        # Round 2: Counter-arguments
        counter_responses = []
        for i, agent_id in enumerate(agent_ids):
            agent_info = self.agents[agent_id]
            persona = agent_info["persona"]

            # Get opponent's position
            opponent_pos = initial_positions[1 - i]["position"]

            prompt = f"DEBATE: {query}\n\nYour opponent argued:\n{opponent_pos[:300]}...\n\nAs {persona.name}, counter-argue or refine your position. What are they missing?"

            deps = AgentDependencies(
                vector_rag=self.vector_rags[agent_id],
                persona=persona,
                conversation_history=state["conversation_history"],
                mcp_manager=self.mcp_manager
            )

            result = await agent_info["agent"].run(prompt, deps=deps)

            counter_responses.append({
                "agent": agent_id,
                "agent_name": persona.name,
                "counter": result.data
            })

        return {
            **state,
            "panel_responses": initial_positions + counter_responses,
            "panel_participants": agent_ids
        }

    async def _synthesize_response(self, state: ConversationState) -> ConversationState:
        """Synthesize final response for user"""

        if state["collaboration_mode"] == "single":
            # Single agent - response is ready
            final_response = f"**{self.agents[state['selected_agent']]['persona'].name}:**\n\n{state['current_response']}"

        elif state["collaboration_mode"] == "panel":
            # Panel discussion - combine responses
            final_response = "## 🤝 Collaborative Panel Discussion\n\n"
            for resp in state["panel_responses"]:
                final_response += f"### {resp['agent_name']}\n{resp['response']}\n\n---\n\n"

        elif state["collaboration_mode"] == "debate":
            # Debate - format positions and counters
            final_response = "## 💭 Expert Debate\n\n"
            positions = [r for r in state["panel_responses"] if "position" in r]
            counters = [r for r in state["panel_responses"] if "counter" in r]

            final_response += "### Opening Positions\n\n"
            for pos in positions:
                final_response += f"**{pos['agent_name']}:**\n{pos['position']}\n\n"

            final_response += "### Counter-Arguments\n\n"
            for counter in counters:
                final_response += f"**{counter['agent_name']}:**\n{counter['counter']}\n\n"

        else:
            final_response = state["current_response"]

        return {
            **state,
            "final_response": final_response
        }

    async def run(
        self,
        user_query: str,
        session_id: str = "default",
        conversation_history: Optional[List[Dict[str, str]]] = None,
        collaboration_mode: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run the orchestrator with a user query

        Args:
            user_query: User's question
            session_id: Session ID for checkpointing
            conversation_history: Optional conversation history
            collaboration_mode: Optional collaboration mode override ("single", "panel", "debate")

        Returns:
            Final conversation state with response
        """
        # Create initial state
        initial_state = create_initial_state(
            user_query=user_query,
            session_id=session_id,
            conversation_history=conversation_history,
            collaboration_mode=collaboration_mode
        )

        # Run workflow
        config = {"configurable": {"thread_id": session_id}}
        final_state = await self.app.ainvoke(initial_state, config)

        return {
            "response": final_state["final_response"],
            "agent_used": final_state["selected_agent"],
            "collaboration_mode": final_state["collaboration_mode"],
            "routing_scores": final_state["routing_scores"],
            "session_id": session_id
        }


if __name__ == "__main__":
    """Test orchestrator"""
    import asyncio

    async def test():
        orchestrator = CelebrityOrchestrator()

        # Test single agent
        print("\n🧪 Test 1: Single Agent Query")
        result = await orchestrator.run(
            "How do I measure product-market fit?",
            session_id="test_session_1"
        )
        print(f"\nAgent: {result['agent_used']}")
        print(f"Response: {result['response'][:300]}...")

        # Test panel discussion
        print("\n\n🧪 Test 2: Panel Discussion")
        result = await orchestrator.run(
            "What makes a great startup? Let's have a panel discussion.",
            session_id="test_session_2"
        )
        print(f"\nMode: {result['collaboration_mode']}")
        print(f"Response: {result['response'][:500]}...")

    asyncio.run(test())
