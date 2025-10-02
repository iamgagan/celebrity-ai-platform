"""
Agentic Celebrity AI Web Application
FastAPI app with Pydantic AI + LangGraph hybrid architecture
"""

import os
import sys
import uuid
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv
import asyncio

# Add agentic module to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'agentic'))

from orchestration.graph import CelebrityOrchestrator
from memory.memory_manager import MemoryManager

# Load environment
load_dotenv()

# Initialize FastAPI
app = FastAPI(
    title="Celebrity AI Advisory Platform",
    description="The world's first authentic celebrity AI advisory platform",
    version="2.0.0-agentic"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Templates
templates = Jinja2Templates(directory="templates")

# Global instances
orchestrator: Optional[CelebrityOrchestrator] = None
memory_manager: Optional[MemoryManager] = None


# === Pydantic Models ===

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: str = "default_user"
    collaboration_mode: Optional[str] = None  # "single", "panel", "debate"


class ChatResponse(BaseModel):
    response: str
    agent_used: str
    collaboration_mode: str
    session_id: str
    routing_scores: Dict[str, float]


class SessionInfo(BaseModel):
    session_id: str
    user_id: str
    message_count: int
    started_at: str


class SystemStats(BaseModel):
    total_agents: int
    total_knowledge_chunks: int
    active_sessions: int
    system_status: str


# === Startup/Shutdown ===

@app.on_event("startup")
async def startup_event():
    """Initialize the agentic system"""
    global orchestrator, memory_manager

    print("🚀 Starting Agentic Celebrity AI Platform...")

    # Initialize memory manager
    memory_manager = MemoryManager()

    # Initialize orchestrator
    try:
        orchestrator = CelebrityOrchestrator()

        # Initialize MCP async
        if orchestrator.mcp_manager:
            await orchestrator.mcp_manager.initialize()

        print("✅ Agentic system ready!")
    except Exception as e:
        print(f"❌ Error initializing orchestrator: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    print("👋 Shutting down Agentic Celebrity AI Platform...")


# === Routes ===

@app.get("/")
async def home(request: Request):
    """Serve the main UI"""
    return templates.TemplateResponse("agentic.html", {
        "request": request,
        "title": "Celebrity AI Advisory Platform"
    })


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint
    Routes query through LangGraph orchestrator
    """
    if not orchestrator:
        raise HTTPException(status_code=503, detail="System not initialized")

    # Generate session ID if not provided
    session_id = request.session_id or f"{request.user_id}_{uuid.uuid4().hex[:8]}"

    # Get or create session
    session = memory_manager.load_session(session_id)
    if not session:
        session = memory_manager.create_session(
            session_id=session_id,
            user_id=request.user_id
        )

    # Get conversation history
    conversation_history = memory_manager.get_conversation_history(session_id)

    # Add user message to memory
    memory_manager.add_message(
        session_id=session_id,
        role="user",
        content=request.message
    )

    try:
        # Run orchestrator
        result = await orchestrator.run(
            user_query=request.message,
            session_id=session_id,
            conversation_history=conversation_history,
            collaboration_mode=request.collaboration_mode
        )

        # Add assistant response to memory
        memory_manager.add_message(
            session_id=session_id,
            role="assistant",
            content=result["response"],
            metadata={
                "agent_used": result["agent_used"],
                "collaboration_mode": result["collaboration_mode"]
            }
        )

        # Track agent usage
        memory_manager.increment_agent_usage(
            user_id=request.user_id,
            agent_id=result["agent_used"]
        )

        return ChatResponse(
            response=result["response"],
            agent_used=result["agent_used"],
            collaboration_mode=result["collaboration_mode"],
            session_id=session_id,
            routing_scores=result["routing_scores"]
        )

    except Exception as e:
        print(f"❌ Error in chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint
    Returns response as it's generated
    """
    if not orchestrator:
        raise HTTPException(status_code=503, detail="System not initialized")

    session_id = request.session_id or f"{request.user_id}_{uuid.uuid4().hex[:8]}"

    async def generate():
        """Stream response chunks"""
        try:
            # Get conversation history
            session = memory_manager.load_session(session_id)
            if not session:
                session = memory_manager.create_session(
                    session_id=session_id,
                    user_id=request.user_id
                )

            conversation_history = memory_manager.get_conversation_history(session_id)

            # Add user message
            memory_manager.add_message(
                session_id=session_id,
                role="user",
                content=request.message
            )

            # Run orchestrator
            result = await orchestrator.run(
                user_query=request.message,
                session_id=session_id,
                conversation_history=conversation_history
            )

            # Stream response in chunks
            response = result["response"]
            chunk_size = 50

            for i in range(0, len(response), chunk_size):
                chunk = response[i:i + chunk_size]
                yield f"data: {chunk}\n\n"
                await asyncio.sleep(0.05)  # Simulate streaming

            # Send metadata at the end
            yield f"data: [DONE]\n\n"
            yield f"data: {{'agent': '{result['agent_used']}', 'session_id': '{session_id}'}}\n\n"

            # Save to memory
            memory_manager.add_message(
                session_id=session_id,
                role="assistant",
                content=response,
                metadata={"agent_used": result["agent_used"]}
            )

        except Exception as e:
            yield f"data: [ERROR] {str(e)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )


@app.get("/api/session/{session_id}", response_model=SessionInfo)
async def get_session(session_id: str):
    """Get session information"""
    session = memory_manager.load_session(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return SessionInfo(
        session_id=session.session_id,
        user_id=session.user_id,
        message_count=len(session.messages),
        started_at=session.started_at
    )


@app.get("/api/session/{session_id}/history")
async def get_session_history(session_id: str, last_n: Optional[int] = None):
    """Get conversation history for a session"""
    history = memory_manager.get_conversation_history(session_id, last_n=last_n)

    if not history:
        raise HTTPException(status_code=404, detail="Session not found")

    return {"session_id": session_id, "messages": history}


@app.get("/api/user/{user_id}/stats")
async def get_user_stats(user_id: str):
    """Get user statistics"""
    stats = memory_manager.get_user_stats(user_id)

    if not stats:
        return {"user_id": user_id, "status": "new_user"}

    return stats


@app.get("/api/stats", response_model=SystemStats)
async def get_system_stats():
    """Get system statistics"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="System not initialized")

    total_chunks = sum(
        rag.get_stats()["total_chunks"]
        for rag in orchestrator.vector_rags.values()
    )

    # Count active sessions
    active_sessions = len(list(memory_manager.sessions_dir.glob("*.json")))

    return SystemStats(
        total_agents=len(orchestrator.agents),
        total_knowledge_chunks=total_chunks,
        active_sessions=active_sessions,
        system_status="operational"
    )


@app.get("/api/agents")
async def get_agents():
    """Get information about available agents"""
    if not orchestrator:
        raise HTTPException(status_code=503, detail="System not initialized")

    agents_info = []
    for agent_id, agent_data in orchestrator.agents.items():
        persona = agent_data["persona"]
        rag_stats = orchestrator.vector_rags[agent_id].get_stats()

        agents_info.append({
            "id": agent_id,
            "name": persona.name,
            "title": persona.title,
            "expertise": persona.expertise,
            "personality_traits": persona.personality_traits,
            "total_knowledge_chunks": rag_stats["total_chunks"]
        })

    return {"agents": agents_info}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "orchestrator_ready": orchestrator is not None,
        "memory_ready": memory_manager is not None
    }


if __name__ == "__main__":
    import uvicorn

    print("\n" + "="*60)
    print("🎭 AGENTIC CELEBRITY AI ADVISORY PLATFORM")
    print("="*60)
    print("\n🚀 Starting server...\n")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        log_level="info"
    )
