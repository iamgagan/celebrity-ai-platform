# Celebrity Persona Multi-Agent System

A sophisticated multi-agent system for creating engaging AI interactions with celebrity/influencer personas. Each agent embodies the expertise, communication style, and decision-making patterns of specific public figures.

## 🎭 Current Personas

- **Lenny Rachitsky** - Product & Growth Expert
  - Specializes in: Product management, growth strategies, marketplaces, startups
  - Style: Pragmatic, data-driven, newsletter-format responses with actionable insights

- **Matthew McConaughey** *(Planned)*
  - Specializes in: Philosophy, life wisdom, storytelling
  - Style: Folksy, principle-driven, authentic

## 🏗️ Architecture

```
Celebrity Persona System
├── Agent Framework
│   ├── Base Agent Class (common reasoning & memory)
│   ├── Persona Layer (celebrity-specific traits)
│   └── Agent Router (intelligent query routing)
├── Knowledge Bases
│   ├── Published content (books, articles)
│   ├── Podcast transcripts
│   └── Social media archives
└── Behavioral Modeling
    ├── Speaking patterns
    ├── Decision-making styles
    └── Core values & expertise
```

## 🚀 Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run interactive mode:**
   ```bash
   python main.py
   ```

3. **Single query mode:**
   ```bash
   python main.py "How should I prioritize features in my product roadmap?"
   ```

## 💬 Usage Examples

**Product Questions:**
```
You: How do I know if I've achieved product-market fit?
Lenny: Great question! This is something I see a lot of product teams struggling with...
```

**Growth Questions:**
```
You: What metrics should I track for user retention?
Lenny: From my experience studying high-growth companies...
```

## 🛠️ Technical Features

- **Intelligent Routing**: Automatically selects the best persona for each query
- **Memory System**: Agents remember conversation context and patterns
- **Expertise Matching**: Relevance scoring based on celebrity knowledge areas
- **Extensible Design**: Easy to add new celebrity personas
- **Interactive & CLI Modes**: Flexible usage patterns

## 📂 Project Structure

```
celebrity_persona/
├── src/agents/          # Agent implementations
│   ├── base_agent.py    # Abstract base class
│   ├── agent_router.py  # Query routing logic
│   └── lenny_agent.py   # Lenny Rachitsky implementation
├── config/             # Agent configurations
├── data/               # Knowledge base storage
├── tests/              # Test suite
├── main.py            # Application entry point
└── requirements.txt   # Dependencies
```

## 🔮 Roadmap

- [ ] Add Matthew McConaughey agent
- [ ] Implement RAG (Retrieval Augmented Generation) with real content
- [ ] Add conversation memory persistence
- [ ] Create web interface
- [ ] Integration with LLM APIs (OpenAI, Anthropic)
- [ ] Advanced behavioral pattern matching
- [ ] Multi-turn conversation optimization

## 🧪 Development

**Run tests:**
```bash
pytest tests/
```

**Format code:**
```bash
black src/
```

**Add new persona:**
1. Create agent class inheriting from `BaseAgent`
2. Implement persona-specific response generation
3. Add configuration to `config/agents.json`
4. Register in `main.py`

## 📊 Features

- ✅ Multi-agent architecture
- ✅ Intelligent query routing
- ✅ Persona-specific response generation
- ✅ Interactive chat interface
- ✅ Memory and context management
- ⏳ Knowledge base integration
- ⏳ Advanced NLP capabilities
- ⏳ Web interface
