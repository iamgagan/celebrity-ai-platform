# 🎭 Celebrity AI Advisory Platform

**The world's first authentic celebrity AI advisory platform** - Get personalized advice from AI versions of Lenny Rachitsky, Paul Graham, and Naval Ravikant.

Built with **Pydantic AI**, **LangGraph**, and **Model Context Protocol (MCP)** for intelligent multi-agent collaboration.

---

## ✨ Features

### 🧠 **3 Celebrity AI Agents**
- **Lenny Rachitsky** - Product Management Expert
- **Paul Graham** - Y Combinator Co-founder & Philosopher
- **Naval Ravikant** - Entrepreneur & Investor

### 🤝 **Multiple Collaboration Modes**
- **Single Agent** - Get advice from one expert
- **Panel Discussion** - Collaborative insights from all 3 agents
- **Debate Mode** - Watch experts debate different perspectives

### 🔍 **Intelligent Features**
- **Semantic Routing** - Automatically routes queries to the most relevant expert (85%+ accuracy)
- **Vector RAG** - 75 knowledge chunks from real writings/podcasts
- **MCP Integration** - Real-time web search, newsletter access, cross-conversation memory
- **Session Memory** - Maintains context across conversations

---

## 🏗️ Architecture

\`\`\`
┌─────────────────────────────────────────────┐
│           User Query                         │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│    LangGraph Orchestrator                    │
│    ├─ Semantic Router (Embeddings)          │
│    ├─ MCP Manager (Web/Newsletters/Memory)  │
│    └─ Collaboration Modes                   │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│    Pydantic AI Agents (3 Celebrities)       │
│    ├─ ChromaDB Vector RAG                   │
│    ├─ 6 Tools per Agent                     │
│    └─ Persona-Driven Responses              │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│  Unified Response (Markdown Formatted)       │
└─────────────────────────────────────────────┘
\`\`\`

### **Tech Stack**
- **Backend**: FastAPI + Python 3.11
- **Agents**: Pydantic AI (type-safe agent framework)
- **Orchestration**: LangGraph (state machine for multi-agent workflows)
- **Vector DB**: ChromaDB (semantic search over knowledge base)
- **LLM**: OpenAI GPT-4o-mini
- **Embeddings**: all-MiniLM-L6-v2 (SentenceTransformers)
- **MCP**: Custom web search, newsletter, and memory servers

---

## 🚀 Quick Start (Local Development)

### **Prerequisites**
- Python 3.11+
- OpenAI API key

### **Installation**

\`\`\`bash
# Clone the repository
git clone https://github.com/iamgagan/celebrity-ai-platform.git
cd celebrity-ai-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements_rag.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
\`\`\`

### **Run the Server**

\`\`\`bash
python agentic_app.py
\`\`\`

Visit **http://127.0.0.1:8000** in your browser.

### **Test API**

\`\`\`bash
# Single agent query
curl -X POST http://127.0.0.1:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -d '{"message": "What is product-market fit?", "user_id": "test", "collaboration_mode": "single"}'

# Panel discussion
curl -X POST http://127.0.0.1:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -d '{"message": "What makes a great product?", "user_id": "test", "collaboration_mode": "panel"}'
\`\`\`

---

## 📦 Project Structure

\`\`\`
celebrity-ai-platform/
├── agentic/                      # Core agentic system
│   ├── agents/
│   │   └── celebrity_agent.py    # Pydantic AI agents with tools
│   ├── orchestration/
│   │   ├── graph.py              # LangGraph orchestrator
│   │   └── state.py              # Conversation state schema
│   ├── rag/
│   │   └── vector_store.py       # ChromaDB vector RAG
│   ├── memory/
│   │   └── memory_manager.py     # Session memory management
│   └── mcp/                      # Model Context Protocol
│       ├── mcp_manager.py        # MCP orchestrator
│       ├── web_search_client.py  # Web search (DuckDuckGo/Brave/Google)
│       ├── newsletter_server.py  # RSS feed parsing
│       └── memory_server.py      # Cross-conversation insights
├── templates/
│   └── agentic.html              # Web UI
├── data/
│   ├── paulgraham/               # Paul Graham essays
│   ├── rag_db/                   # ChromaDB storage (gitignored)
│   └── raw_content/              # Source content files
├── config/
│   └── agents.json               # Agent configuration
├── agentic_app.py                # FastAPI application
├── requirements_rag.txt          # Python dependencies
├── .env.example                  # Environment variables template
└── README.md                     # This file
\`\`\`

---

## 🌐 Production Deployment

### **Environment Variables**

\`\`\`bash
# Required
OPENAI_API_KEY=sk-proj-...

# Optional (for enhanced MCP features)
BRAVE_API_KEY=...              # For better web search
GOOGLE_API_KEY=...             # Alternative web search
GOOGLE_CX=...                  # Google Custom Search Engine ID
\`\`\`

### **Deployment with Docker**

\`\`\`bash
docker build -t celebrity-ai .
docker run -p 8000:8000 --env-file .env celebrity-ai
\`\`\`

### **Deploy to emergent.sh / Render / Railway**

1. Push code to GitHub
2. Connect platform to your repo
3. Set environment variables in dashboard
4. Deploy!

---

## 📊 API Endpoints

### **POST /api/chat**
Main chat endpoint.

**Request**:
\`\`\`json
{
  "message": "Your question here",
  "user_id": "unique_user_id",
  "session_id": "optional_session_id",
  "collaboration_mode": "single|panel|debate"
}
\`\`\`

**Response**:
\`\`\`json
{
  "response": "Agent response...",
  "agent_used": "lenny_rachitsky",
  "collaboration_mode": "single",
  "session_id": "session_123",
  "routing_scores": {
    "lenny_rachitsky": 0.85,
    "paul_graham": 0.42,
    "naval_ravikant": 0.31
  }
}
\`\`\`

### **GET /api/agents**
List all available agents with their expertise.

### **GET /api/stats**
System statistics (total agents, knowledge chunks, active sessions).

### **GET /health**
Health check endpoint.

---

## 🧪 Testing Examples

\`\`\`bash
# Test single agent
curl -X POST http://localhost:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -d '{"message": "How do I measure PMF?", "user_id": "test"}'

# Test panel mode
curl -X POST http://localhost:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -d '{"message": "What makes a great startup?", "user_id": "test", "collaboration_mode": "panel"}'

# Test debate mode
curl -X POST http://localhost:8000/api/chat \\
  -H "Content-Type: application/json" \\
  -d '{"message": "Growth vs profitability?", "user_id": "test", "collaboration_mode": "debate"}'
\`\`\`

---

## 📈 Scaling for Production

### **Recommendations**
1. **Vector DB**: Migrate to Pinecone/Weaviate/Qdrant
2. **Database**: PostgreSQL for sessions/users  
3. **Caching**: Redis for MCP results
4. **Auth**: Implement JWT/OAuth
5. **Monitoring**: Add Sentry for error tracking
6. **Rate Limiting**: Per-user API limits
7. **CDN**: For static assets

---

## 📝 License

MIT License

---

## 🙏 Acknowledgments

Built with **Pydantic AI**, **LangGraph**, and **MCP**

Content from Lenny Rachitsky, Paul Graham, and Naval Ravikant

---

**Built with ❤️ by Gagan**
