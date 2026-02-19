"""
Agents package for arXiv and web-based research paper search.

This package provides two specialized agents designed to work with an orchestrator:
1. arxiv_search_agent: Specialized for arXiv.org papers
2. web_search_agent: Broader research discovery across multiple sources

Both agents can work standalone or be orchestrated by a lead agent.
"""

from .arxiv_search_assistant import arxiv_search_agent
from .web_search_assistant import web_search_agent
from .orchestrator import research_orchestrator


