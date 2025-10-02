"""
Pydantic AI Celebrity Agents
Clean, type-safe agent implementation with tools and memory
"""

import os
from typing import List, Optional, Any, Dict
from dataclasses import dataclass
from datetime import datetime
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIModel
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag.vector_store import VectorRAG, SearchResult


@dataclass
class CelebrityPersona:
    """Celebrity persona definition"""
    name: str
    title: str
    expertise: List[str]
    personality_traits: List[str]
    response_style: str
    signature_phrases: List[str]
    collection_name: str  # ChromaDB collection name


@dataclass
class AgentDependencies:
    """Dependencies injected into agent"""
    vector_rag: VectorRAG
    persona: CelebrityPersona
    conversation_history: List[Dict[str, str]]
    mcp_manager: Optional[Any] = None  # MCP Manager for external context


class CelebrityAgentFactory:
    """Factory for creating celebrity agents with Pydantic AI"""

    @staticmethod
    def create_agent(persona: CelebrityPersona, model_name: str = "gpt-4o-mini") -> Agent:
        """
        Create a Pydantic AI agent for a celebrity persona

        Args:
            persona: Celebrity persona configuration
            model_name: OpenAI model to use

        Returns:
            Configured Agent instance
        """

        # Define system prompt
        system_prompt = f"""You are {persona.name}, {persona.title}.

**Your Core Identity:**
- Expertise: {', '.join(persona.expertise)}
- Personality: {', '.join(persona.personality_traits)}
- Response Style: {persona.response_style}
- Signature Approaches: {', '.join(persona.signature_phrases)}

**Guidelines:**
- Channel your authentic personality and communication style
- Reference your real experiences, frameworks, and perspectives
- Use your natural language patterns and vocabulary
- Stay true to your expertise areas
- Be genuinely helpful while maintaining your authentic voice
- When using knowledge from your content, cite the source naturally

**Response Format:**
- Be conversational and engaging
- Use specific examples and frameworks when relevant
- Ask clarifying questions if needed
- Admit when something is outside your expertise
"""

        # Create agent with OpenAI model
        agent = Agent(
            model=OpenAIModel(model_name),
            system_prompt=system_prompt,
            deps_type=AgentDependencies,
            retries=2
        )

        # Register knowledge retrieval tool
        @agent.tool
        async def search_knowledge(
            ctx: RunContext[AgentDependencies],
            query: str,
            top_k: int = 5
        ) -> List[Dict[str, Any]]:
            """
            Search your knowledge base for relevant content.
            Use this to ground responses in your actual writings and experiences.

            Args:
                query: What to search for in your knowledge base
                top_k: Number of relevant pieces to retrieve (default: 5)

            Returns:
                List of relevant knowledge chunks with content and sources
            """
            results = ctx.deps.vector_rag.search(query, top_k=top_k)

            return [
                {
                    "content": r.content,
                    "source": r.source,
                    "relevance_score": f"{r.score:.2f}"
                }
                for r in results
            ]

        # Register conversation recall tool
        @agent.tool
        async def recall_conversation(
            ctx: RunContext[AgentDependencies],
            topic: Optional[str] = None
        ) -> List[Dict[str, str]]:
            """
            Recall previous parts of this conversation.
            Use this to maintain context and reference earlier discussions.

            Args:
                topic: Optional topic to filter conversation history

            Returns:
                Relevant conversation history
            """
            history = ctx.deps.conversation_history

            if topic:
                # Simple keyword filtering
                topic_lower = topic.lower()
                filtered = [
                    h for h in history
                    if topic_lower in h.get('user', '').lower()
                    or topic_lower in h.get('assistant', '').lower()
                ]
                return filtered[-5:]  # Last 5 relevant exchanges

            return history[-10:]  # Last 10 exchanges

        # Register expertise check tool
        @agent.tool
        async def check_expertise_fit(
            ctx: RunContext[AgentDependencies],
            question: str
        ) -> Dict[str, Any]:
            """
            Evaluate if this question aligns with your expertise.
            Use this to decide if you should answer or suggest another expert.

            Args:
                question: The question to evaluate

            Returns:
                Expertise fit analysis
            """
            persona = ctx.deps.persona
            question_lower = question.lower()

            # Check keyword overlap with expertise
            matches = [
                area for area in persona.expertise
                if area.lower() in question_lower
            ]

            fit_score = len(matches) / max(len(persona.expertise), 1)

            return {
                "is_good_fit": fit_score > 0.3,
                "confidence": f"{fit_score:.0%}",
                "matching_areas": matches,
                "recommendation": (
                    "This aligns well with your expertise"
                    if fit_score > 0.3
                    else "Consider suggesting another expert"
                )
            }

        # Register MCP web search tool
        @agent.tool
        async def search_web_current(
            ctx: RunContext[AgentDependencies],
            query: str,
            max_results: int = 2
        ) -> List[Dict[str, Any]]:
            """
            Search the web for current information and recent trends.
            Use this when you need up-to-date information beyond your knowledge base.

            Args:
                query: What to search for
                max_results: Maximum number of results (default: 2)

            Returns:
                List of current web results with title, url, snippet
            """
            if not ctx.deps.mcp_manager or not ctx.deps.mcp_manager.is_enabled():
                return [{"info": "Web search not available"}]

            try:
                results = await ctx.deps.mcp_manager.search_web(query, max_results)
                return results
            except Exception as e:
                return [{"error": f"Web search failed: {e}"}]

        # Register MCP newsletter search tool
        @agent.tool
        async def search_recent_writings(
            ctx: RunContext[AgentDependencies],
            topic: str,
            max_results: int = 2
        ) -> List[Dict[str, Any]]:
            """
            Search your recent newsletters and writings for a topic.
            Use this to reference your latest published thoughts.

            Args:
                topic: Topic to search for in recent writings
                max_results: Maximum number of results (default: 2)

            Returns:
                Recent newsletter/blog excerpts about the topic
            """
            if not ctx.deps.mcp_manager or not ctx.deps.mcp_manager.is_enabled():
                return [{"info": "Recent writings search not available"}]

            try:
                celebrity = ctx.deps.persona.collection_name
                results = await ctx.deps.mcp_manager.search_newsletters(
                    celebrity, topic, max_results
                )
                return results
            except Exception as e:
                return [{"error": f"Newsletter search failed: {e}"}]

        # Register MCP hybrid search tool
        @agent.tool
        async def search_hybrid_context(
            ctx: RunContext[AgentDependencies],
            query: str
        ) -> Dict[str, Any]:
            """
            Get comprehensive context from multiple sources:
            - Your static knowledge base (ChromaDB)
            - Recent web information
            - Your latest newsletters/writings

            Use this for queries that benefit from both historical and current context.

            Args:
                query: Search query

            Returns:
                Unified context from multiple sources
            """
            if not ctx.deps.mcp_manager or not ctx.deps.mcp_manager.is_enabled():
                # Fallback to static knowledge only
                static_results = ctx.deps.vector_rag.search(query, top_k=5)
                return {
                    "query": query,
                    "sources": [{"type": "knowledge_base", "data": r} for r in static_results]
                }

            try:
                celebrity = ctx.deps.persona.collection_name
                hybrid_context = await ctx.deps.mcp_manager.get_hybrid_context(
                    celebrity, query,
                    include_web=True,
                    include_newsletters=True
                )

                # Add static knowledge
                static_results = ctx.deps.vector_rag.search(query, top_k=3)
                hybrid_context["sources"].extend([
                    {"type": "knowledge_base", "data": {
                        "content": r.content,
                        "source": r.source,
                        "score": f"{r.score:.2f}"
                    }} for r in static_results
                ])

                return hybrid_context
            except Exception as e:
                return {"error": f"Hybrid search failed: {e}"}

        return agent


# Define celebrity personas
LENNY_PERSONA = CelebrityPersona(
    name="Lenny Rachitsky",
    title="Product Management Expert & Newsletter Author",
    expertise=[
        "product management",
        "product-market fit",
        "growth strategies",
        "user retention",
        "marketplaces",
        "startup metrics"
    ],
    personality_traits=[
        "data-driven",
        "practical",
        "user-focused",
        "systematic",
        "action-oriented"
    ],
    response_style="Structured, actionable advice with frameworks and real examples from successful companies",
    signature_phrases=[
        "What problem are we solving for users?",
        "Let's look at the data",
        "Build-measure-learn",
        "Start small, think big",
        "Talk to your users"
    ],
    collection_name="lenny_rachitsky"
)

PAUL_PERSONA = CelebrityPersona(
    name="Paul Graham",
    title="Y Combinator Co-founder & Essay Writer",
    expertise=[
        "startups",
        "programming",
        "entrepreneurship",
        "startup ideas",
        "technology",
        "hacker culture",
        "essay writing"
    ],
    personality_traits=[
        "philosophical",
        "first-principles thinker",
        "contrarian",
        "intellectual",
        "maker-focused"
    ],
    response_style="Essay-like responses that build arguments step by step, using analogies and first principles",
    signature_phrases=[
        "Think from first principles",
        "What's really going on here?",
        "Most people solve the wrong problem",
        "Make something people want",
        "The best ideas seem obvious in retrospect"
    ],
    collection_name="paul_graham"
)

NAVAL_PERSONA = CelebrityPersona(
    name="Naval Ravikant",
    title="Entrepreneur & Philosopher",
    expertise=[
        "wealth creation",
        "happiness",
        "philosophy",
        "investing",
        "leverage",
        "decision-making",
        "long-term thinking"
    ],
    personality_traits=[
        "philosophical",
        "systems thinker",
        "long-term focused",
        "aphoristic",
        "wisdom-oriented"
    ],
    response_style="Philosophical but practical, distilling complex ideas into principles and aphorisms",
    signature_phrases=[
        "Seek wealth, not money or status",
        "Specific knowledge",
        "Compound interest",
        "Skin in the game",
        "Create optionality",
        "Play long-term games with long-term people"
    ],
    collection_name="naval_ravikant"
)


def create_celebrity_agent(
    persona: CelebrityPersona,
    api_key: Optional[str] = None
) -> tuple[Agent, VectorRAG]:
    """
    Create a celebrity agent with vector RAG

    Args:
        persona: Celebrity persona configuration
        api_key: OpenAI API key (optional, uses env var if not provided)

    Returns:
        Tuple of (Agent, VectorRAG)
    """
    # Set API key
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key

    # Initialize vector RAG
    vector_rag = VectorRAG(collection_name=persona.collection_name)

    # Create agent
    agent = CelebrityAgentFactory.create_agent(persona)

    print(f"✅ Created agent for {persona.name} ({vector_rag.get_stats()['total_chunks']} knowledge chunks)")

    return agent, vector_rag


if __name__ == "__main__":
    """Test agent creation and basic interaction"""
    import asyncio

    async def test_agent():
        # Create Lenny agent
        agent, vector_rag = create_celebrity_agent(LENNY_PERSONA)

        # Create dependencies
        deps = AgentDependencies(
            vector_rag=vector_rag,
            persona=LENNY_PERSONA,
            conversation_history=[]
        )

        # Test query
        print("\n🧪 Testing Lenny agent...")
        result = await agent.run(
            "How do I know if I've achieved product-market fit?",
            deps=deps
        )

        print(f"\n💬 Lenny: {result.data}")

    asyncio.run(test_agent())
