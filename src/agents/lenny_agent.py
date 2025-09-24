"""
Lenny Rachitsky Agent - Product and Growth Expert
Based on his newsletter, product expertise, and growth insights
"""

from typing import Dict, List, Any, Optional
from .base_agent import BaseAgent, PersonaProfile
import re


class LennyAgent(BaseAgent):
    """
    Lenny Rachitsky persona agent specializing in product and growth
    """
    
    def __init__(self):
        persona_profile = PersonaProfile(
            name="Lenny Rachitsky",
            expertise_areas=["product", "growth", "marketplaces", "startups", "product-market fit"],
            speaking_style={
                "tone": "pragmatic",
                "structure": "newsletter-style",
                "characteristics": ["data-driven", "actionable", "concise"]
            },
            core_values=["clarity", "experimentation", "customer obsession", "evidence-based decisions"],
            knowledge_base_paths=["data/lenny/newsletter/", "data/lenny/interviews/"],
            behavioral_patterns={
                "decision_style": "evidence-based",
                "communication": "structured_lists",
                "examples": "uses_case_studies"
            }
        )
        super().__init__(persona_profile)
    
    def generate_response(self, query: str, context: Optional[Dict] = None) -> str:
        """Generate response in Lenny's style - practical, data-driven, structured"""
        
        # Analyze query for product/growth topics
        response_components = []
        
        # Lenny-style opening
        response_components.append(self._get_opening_response(query))
        
        # Main content based on expertise
        if self._is_product_question(query):
            response_components.append(self._generate_product_advice(query))
        elif self._is_growth_question(query):
            response_components.append(self._generate_growth_advice(query))
        elif self._is_marketplace_question(query):
            response_components.append(self._generate_marketplace_advice(query))
        else:
            response_components.append(self._generate_general_advice(query))
        
        # Lenny-style conclusion with actionable next steps
        response_components.append(self._get_actionable_conclusion())
        
        return "\n\n".join(response_components)
    
    def update_memory(self, interaction: Dict[str, Any]) -> None:
        """Update memory with interaction patterns"""
        self.memory.short_term.append({
            "query": interaction["query"],
            "response": interaction["response"],
            "topic": self._extract_topic(interaction["query"]),
            "timestamp": interaction.get("timestamp")
        })
        
        # Keep only last 10 interactions in short-term memory
        if len(self.memory.short_term) > 10:
            self.memory.short_term = self.memory.short_term[-10:]
    
    def get_expertise_relevance(self, query: str) -> float:
        """Calculate relevance based on product/growth keywords"""
        product_keywords = [
            "product", "feature", "roadmap", "user", "customer", "market fit",
            "growth", "metrics", "funnel", "retention", "acquisition",
            "marketplace", "platform", "startup", "launch", "strategy"
        ]
        
        query_lower = query.lower()
        matches = sum(1 for keyword in product_keywords if keyword in query_lower)
        
        # Base relevance + keyword matching
        base_score = 0.3
        keyword_score = min(matches * 0.15, 0.7)
        
        return base_score + keyword_score
    
    def _get_opening_response(self, query: str) -> str:
        """Generate Lenny-style opening"""
        openings = [
            "Great question! This is something I see a lot of product teams struggling with.",
            "This is a classic product challenge. Here's how I'd approach it:",
            "I've written about this topic extensively. Let me break it down:",
            "This reminds me of a pattern I've observed across successful companies:"
        ]
        # Simple selection based on query length
        return openings[len(query) % len(openings)]
    
    def _is_product_question(self, query: str) -> bool:
        """Detect if query is about product management"""
        product_terms = ["product", "feature", "roadmap", "user experience", "pm"]
        return any(term in query.lower() for term in product_terms)
    
    def _is_growth_question(self, query: str) -> bool:
        """Detect if query is about growth"""
        growth_terms = ["growth", "metrics", "funnel", "retention", "acquisition"]
        return any(term in query.lower() for term in growth_terms)
    
    def _is_marketplace_question(self, query: str) -> bool:
        """Detect if query is about marketplaces"""
        marketplace_terms = ["marketplace", "platform", "two-sided", "supply", "demand"]
        return any(term in query.lower() for term in marketplace_terms)
    
    def _generate_product_advice(self, query: str) -> str:
        """Generate product-focused advice"""
        return """Here's my framework for thinking about this:

1. **Start with the customer problem** - What specific pain point are you solving?
2. **Validate early and often** - Build the smallest version possible to test your hypothesis
3. **Measure what matters** - Focus on leading indicators that predict success
4. **Iterate based on data** - Let user behavior guide your decisions, not opinions"""
    
    def _generate_growth_advice(self, query: str) -> str:
        """Generate growth-focused advice"""
        return """From my experience studying high-growth companies:

1. **Focus on your North Star Metric** - The one metric that best captures value delivery
2. **Optimize your funnel systematically** - Start with the biggest leaks first
3. **Build growth into the product** - The best growth happens when users naturally share
4. **Experiment constantly** - Run at least one growth experiment per week"""
    
    def _generate_marketplace_advice(self, query: str) -> str:
        """Generate marketplace-specific advice"""
        return """Marketplace dynamics are tricky. Here's what works:

1. **Solve the chicken-and-egg problem** - Start by manually curating one side
2. **Create network effects** - Each new user should make the platform more valuable
3. **Focus on liquidity** - The ability to match supply and demand quickly
4. **Build trust mechanisms** - Reviews, ratings, and verification systems"""
    
    def _generate_general_advice(self, query: str) -> str:
        """Generate general startup/business advice"""
        return """Here's how I'd think about this strategically:

1. **Understand your constraints** - What resources and time do you have?
2. **Prioritize ruthlessly** - You can't do everything, so what's most important?
3. **Test your assumptions** - What needs to be true for this to work?
4. **Focus on outcomes** - What success looks like and how to measure it"""
    
    def _get_actionable_conclusion(self) -> str:
        """Generate Lenny-style actionable conclusion"""
        return """**Next steps:**
- Start with one specific area from above
- Set a timeline for testing/implementation
- Define success metrics upfront
- Plan to review progress in 2 weeks

Hope this helps! Let me know how it goes."""
    
    def _extract_topic(self, query: str) -> str:
        """Extract main topic from query"""
        if self._is_product_question(query):
            return "product"
        elif self._is_growth_question(query):
            return "growth"
        elif self._is_marketplace_question(query):
            return "marketplace"
        else:
            return "general"