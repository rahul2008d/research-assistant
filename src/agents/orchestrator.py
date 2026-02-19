"""
Research Orchestrator Agent
===========================
Main orchestrator that routes queries to specialized research agents.

This orchestrator intelligently routes research queries to either:
- ArXiv Search Assistant: For arXiv.org specific searches
- Web Search Assistant: For broader research discovery and analysis

Following the Strands multi-agent orchestration pattern.
"""

from strands import Agent
from models import model
from .arxiv_search_assistant import arxiv_search_agent
from .web_search_assistant import web_search_agent


# Define the orchestrator system prompt with clear routing guidance
ORCHESTRATOR_SYSTEM_PROMPT = """You are a research orchestrator that routes queries to specialized research agents:

**Available Specialized Agents:**

1. **arxiv_search_agent** - Use for:
   - Searching arXiv.org papers specifically
   - Getting details about arXiv papers by ID
   - Queries mentioning "arXiv" explicitly
   - Fast searches for preprints in physics, math, CS, biology
   - Example queries: "Find arXiv papers on transformers", "Get arXiv paper 2301.07041"

2. **web_search_agent** - Use for:
   - Broader research discovery beyond arXiv
   - Cross-source paper retrieval from OpenAlex, Semantic Scholar, and Google Scholar (SerpAPI)
   - Short trend summaries grounded in retrieved papers
   - Finding additional links/citations when arXiv coverage is limited
   - Queries about "web sources", "trends", "recent papers", "citations", "scholar"
   - Example queries: "What are recent trends in LLMs from web sources?", "Find scholar links for diffusion papers"

**Routing Strategy:**

- For **arXiv-specific** queries → Use arxiv_search_agent
- For **analysis/trends using web sources** → Use web_search_agent  
- For **comprehensive research** → Use BOTH agents and synthesize results
- For **simple questions** not requiring deep research → Answer directly

**How to Route:**
1. Analyze the user's query intent
2. Determine which agent(s) can best answer
3. Call the appropriate agent tool(s)
4. Synthesize results if using multiple agents
5. Present a comprehensive, well-structured response

Always select the most appropriate agent(s) based on the query type and user needs.
When using web_search_agent, prefer tool-backed evidence and include source links in the response."""


# Create the orchestrator agent with both specialized agents as tools
research_orchestrator = Agent(
    description="Research Orchestrator - Routes queries to specialized research agents",
    model=model,
    system_prompt=ORCHESTRATOR_SYSTEM_PROMPT,
    tools=[arxiv_search_agent, web_search_agent]
)
