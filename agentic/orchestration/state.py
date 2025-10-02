"""
LangGraph State Definitions
Manages conversation state across multi-agent interactions
"""

from typing import List, Dict, Any, Optional, Annotated
from datetime import datetime
from langgraph.graph.message import add_messages

# Use typing_extensions for Python < 3.12 compatibility
try:
    from typing_extensions import TypedDict
except ImportError:
    from typing import TypedDict


class ConversationState(TypedDict):
    """
    State schema for celebrity AI conversations

    This state is passed between all nodes in the LangGraph workflow
    """
    # Core conversation
    messages: Annotated[List[Dict[str, str]], add_messages]  # Conversation messages with LangGraph merge
    user_query: str  # Current user question

    # Routing and agent selection
    selected_agent: Optional[str]  # Which celebrity agent to use
    routing_scores: Dict[str, float]  # Expertise scores for each agent
    routing_reason: str  # Why this agent was selected

    # Multi-agent collaboration
    collaboration_mode: str  # "single", "panel", "debate"
    panel_participants: List[str]  # List of agent IDs in panel
    panel_responses: List[Dict[str, Any]]  # Responses from each panel member

    # Context and memory
    conversation_history: List[Dict[str, str]]  # Full conversation history
    user_profile: Dict[str, Any]  # User preferences and context

    # Agent responses
    current_response: str  # Response being generated
    final_response: str  # Final formatted response to user

    # Metadata
    session_id: str  # Unique session identifier
    timestamp: str  # Current timestamp
    tool_calls: List[Dict[str, Any]]  # Tools called during this turn

    # Control flow
    next_action: str  # Next step in the workflow
    requires_human_input: bool  # Whether to pause for human approval
    error: Optional[str]  # Error message if something failed


class MemoryState(TypedDict):
    """State for long-term memory persistence"""
    user_id: str
    session_ids: List[str]
    total_conversations: int
    topics_discussed: List[str]
    preferred_agents: Dict[str, int]  # Count of interactions per agent
    key_insights: List[Dict[str, Any]]  # Important moments to remember
    last_interaction: str


def create_initial_state(
    user_query: str,
    session_id: str,
    user_profile: Optional[Dict[str, Any]] = None,
    conversation_history: Optional[List[Dict[str, str]]] = None,
    collaboration_mode: Optional[str] = None
) -> ConversationState:
    """
    Create initial conversation state

    Args:
        user_query: User's question or message
        session_id: Unique session identifier
        user_profile: Optional user context
        conversation_history: Optional conversation history
        collaboration_mode: Optional collaboration mode override ("single", "panel", "debate")

    Returns:
        Initial ConversationState
    """
    return ConversationState(
        messages=[],
        user_query=user_query,
        selected_agent=None,
        routing_scores={},
        routing_reason="",
        collaboration_mode=collaboration_mode or "single",
        panel_participants=[],
        panel_responses=[],
        conversation_history=conversation_history or [],
        user_profile=user_profile or {},
        current_response="",
        final_response="",
        session_id=session_id,
        timestamp=datetime.now().isoformat(),
        tool_calls=[],
        next_action="route",
        requires_human_input=False,
        error=None
    )


def update_state(
    state: ConversationState,
    **updates
) -> ConversationState:
    """
    Update conversation state with new values

    Args:
        state: Current state
        **updates: Key-value pairs to update

    Returns:
        Updated ConversationState
    """
    new_state = state.copy()
    new_state.update(updates)
    new_state["timestamp"] = datetime.now().isoformat()
    return new_state
