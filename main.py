#!/usr/bin/env python3
"""
Celebrity Persona Multi-Agent System
Main application entry point
"""

import sys
import json
from pathlib import Path
from src.agents.agent_router import AgentRouter
from src.agents.lenny_agent import LennyAgent


def load_config():
    """Load agent configuration from JSON file"""
    config_path = Path("config/agents.json")
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r') as f:
        return json.load(f)


def setup_agents(router: AgentRouter, config: dict):
    """Initialize and register all agents"""
    
    # For now, we'll manually register the Lenny agent
    # In the future, this would dynamically create agents based on config
    lenny_agent = LennyAgent()
    router.register_agent("lenny", lenny_agent)
    
    print(f"Registered {len(router.agents)} agent(s)")
    for agent_id, agent in router.agents.items():
        print(f"  - {agent_id}: {agent.persona.name} ({', '.join(agent.persona.expertise_areas)})")


def interactive_mode(router: AgentRouter):
    """Run interactive chat mode"""
    print("\n🎭 Celebrity Persona Multi-Agent System")
    print("=" * 50)
    print("Ask questions and get responses from celebrity personas!")
    print("Type 'quit' to exit, 'agents' to see available agents, 'stats' for routing stats\n")
    
    while True:
        try:
            query = input("You: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                print("Goodbye! 👋")
                break
            
            elif query.lower() == 'agents':
                agents = router.get_available_agents()
                print("\nAvailable agents:")
                for agent_id, info in agents.items():
                    print(f"  • {info['name']} - {', '.join(info['expertise_areas'])}")
                print()
                continue
            
            elif query.lower() == 'stats':
                stats = router.get_routing_stats()
                print(f"\nRouting Stats:")
                print(f"  Total queries: {stats['total_queries']}")
                if stats.get('agent_usage'):
                    print("  Agent usage:")
                    for agent_id, count in stats['agent_usage'].items():
                        print(f"    {agent_id}: {count}")
                print()
                continue
            
            if not query:
                continue
            
            # Process query
            result = router.process_query(query)
            
            if result["success"]:
                print(f"\n{result['persona_name']}: {result['response']}\n")
            else:
                print(f"\n❌ Error: {result['error']}\n")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}\n")


def main():
    """Main application entry point"""
    try:
        # Load configuration
        config = load_config()
        print(f"Loaded configuration for {config['project_name']}")
        
        # Initialize router
        router = AgentRouter()
        
        # Setup agents
        setup_agents(router, config)
        
        # Check command line arguments
        if len(sys.argv) > 1:
            # Single query mode
            query = " ".join(sys.argv[1:])
            result = router.process_query(query)
            
            if result["success"]:
                print(f"{result['persona_name']}: {result['response']}")
            else:
                print(f"Error: {result['error']}")
        else:
            # Interactive mode
            interactive_mode(router)
    
    except Exception as e:
        print(f"Failed to start application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()