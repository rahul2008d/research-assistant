"""
Minimal Web Search Assistant
===========================
Simple and performant research assistant focused on two reliable APIs:
- OpenAlex (broad paper discovery)
- Semantic Scholar (metadata + citations)
"""

import os
import time
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

import requests
from strands import Agent, tool

from models import model
from schema import WebSearchResult, ScholarlyPaper


OPENALEX_API = "https://api.openalex.org/works"
SEMANTIC_SCHOLAR_API = "https://api.semanticscholar.org/graph/v1/paper/search"
SERPAPI_API = "https://serpapi.com/search.json"
OPENALEX_EMAIL = os.getenv("OPENALEX_EMAIL")
SERPAPI_KEY = os.getenv("SERPAPI_API_KEY") or os.getenv("SERPAPI_KEY")

REQUEST_TIMEOUT = 10
RATE_LIMIT_DELAY = 0.25
_session = requests.Session()


def _request_json(url: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    try:
        time.sleep(RATE_LIMIT_DELAY)
        response = _session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def _openalex_abstract(inverted_index: Optional[Dict[str, List[int]]]) -> str:
    if not inverted_index:
        return ""
    positions: Dict[int, str] = {}
    for token, index_list in inverted_index.items():
        for idx in index_list:
            positions[idx] = token
    if not positions:
        return ""
    ordered = [positions[i] for i in sorted(positions.keys())]
    return " ".join(ordered)


def _build_openalex_filters(time_filter: Optional[str]) -> Optional[str]:
    if not time_filter or time_filter == "all_time":
        return None
    now = datetime.utcnow()
    if time_filter == "week":
        return f"from_publication_date:{(now - timedelta(days=7)).date().isoformat()}"
    if time_filter == "month":
        return f"from_publication_date:{(now - timedelta(days=30)).date().isoformat()}"
    if time_filter == "year":
        return f"from_publication_date:{(now - timedelta(days=365)).date().isoformat()}"
    return None


def _extract_year(text: Optional[str]) -> Optional[int]:
    if not text:
        return None
    for token in str(text).replace(",", " ").split():
        if token.isdigit() and len(token) == 4:
            year = int(token)
            if 1900 <= year <= 2100:
                return year
    return None


@tool
def search_research_papers_web(
    query: str,
    max_results: int = 8,
    time_filter: Optional[str] = None,
) -> List[WebSearchResult]:
    """Search papers from OpenAlex with lightweight parsing and validation-safe output."""
    limit = max(1, min(max_results, 20))
    params: Dict[str, Any] = {
        "search": query,
        "per-page": limit,
    }

    if OPENALEX_EMAIL:
        params["mailto"] = OPENALEX_EMAIL

    api_filter = _build_openalex_filters(time_filter)
    if api_filter:
        params["filter"] = api_filter

    payload = _request_json(OPENALEX_API, params)
    if not payload or "results" not in payload:
        return []

    results: List[WebSearchResult] = []
    for item in payload["results"]:
        try:
            title = item.get("title") or "Untitled"
            doi = item.get("doi")
            paper_url = doi if doi else item.get("id")
            if not paper_url:
                continue

            abstract = _openalex_abstract(item.get("abstract_inverted_index"))
            snippet = (abstract[:300] + "...") if len(abstract) > 300 else (abstract or title)

            raw_score = item.get("relevance_score", 0.0)
            score = max(0.0, min(float(raw_score), 1.0))

            results.append(
                WebSearchResult(
                    title=title,
                    url=paper_url,
                    snippet=snippet,
                    source="openalex",
                    published_date=item.get("publication_date"),
                    score=score,
                )
            )
        except Exception:
            continue

    return results


@tool
def search_semantic_scholar(
    query: str,
    max_results: int = 8,
    year_range: Optional[tuple] = None,
) -> List[ScholarlyPaper]:
    """Search Semantic Scholar and return compact structured paper metadata."""
    limit = max(1, min(max_results, 20))
    params: Dict[str, Any] = {
        "query": query,
        "limit": limit,
        "fields": "paperId,title,abstract,year,authors,venue,citationCount,externalIds,url",
    }

    if year_range and len(year_range) == 2:
        params["year"] = f"{year_range[0]}-{year_range[1]}"

    payload = _request_json(SEMANTIC_SCHOLAR_API, params)
    if not payload or "data" not in payload:
        return []

    papers: List[ScholarlyPaper] = []
    for item in payload["data"]:
        try:
            paper_id = item.get("paperId", "")
            paper_url = item.get("url") or (f"https://www.semanticscholar.org/paper/{paper_id}" if paper_id else None)
            if not paper_url:
                continue

            authors = [a.get("name", "Unknown") for a in item.get("authors", [])]
            external_ids = item.get("externalIds") or {}

            papers.append(
                ScholarlyPaper(
                    title=item.get("title") or "Untitled",
                    authors=authors,
                    abstract=item.get("abstract") or "",
                    year=item.get("year"),
                    venue=item.get("venue") or "",
                    url=paper_url,
                    pdf_url=None,
                    doi=external_ids.get("DOI"),
                    arxiv_id=external_ids.get("ArXiv"),
                    citation_count=item.get("citationCount", 0),
                    source="semantic_scholar",
                    paper_id=paper_id,
                    keywords=[],
                )
            )
        except Exception:
            continue

    return papers


@tool
def search_google_scholar_serpapi(
    query: str,
    max_results: int = 8,
    year_range: Optional[tuple] = None,
) -> List[ScholarlyPaper]:
    """Search Google Scholar via SerpAPI for broader web-academic coverage."""
    if not SERPAPI_KEY:
        return []

    limit = max(1, min(max_results, 20))
    params: Dict[str, Any] = {
        "engine": "google_scholar",
        "q": query,
        "num": limit,
        "api_key": SERPAPI_KEY,
    }

    if year_range and len(year_range) == 2:
        params["as_ylo"] = year_range[0]
        params["as_yhi"] = year_range[1]

    payload = _request_json(SERPAPI_API, params)
    if not payload or "organic_results" not in payload:
        return []

    papers: List[ScholarlyPaper] = []
    for item in payload.get("organic_results", []):
        try:
            title = item.get("title") or "Untitled"
            link = item.get("link")
            if not link:
                continue

            publication_info = item.get("publication_info") or {}
            summary = publication_info.get("summary", "")
            author_items = publication_info.get("authors") or []
            authors = [a.get("name", "Unknown") for a in author_items] if author_items else ["Unknown"]

            inline_links = item.get("inline_links") or {}
            cited_by = inline_links.get("cited_by") or {}
            citation_count = cited_by.get("total", 0)

            papers.append(
                ScholarlyPaper(
                    title=title,
                    authors=authors,
                    abstract=item.get("snippet") or "",
                    year=_extract_year(summary),
                    venue=summary,
                    url=link,
                    pdf_url=item.get("resources", [{}])[0].get("link") if item.get("resources") else None,
                    doi=None,
                    arxiv_id=None,
                    citation_count=int(citation_count) if str(citation_count).isdigit() else 0,
                    source="google_scholar",
                    paper_id=item.get("result_id"),
                    keywords=[],
                )
            )
        except Exception:
            continue

    return papers


_web_search_assistant = Agent(
    name="Web Search Research Assistant",
    description="Simple web research assistant using OpenAlex and Semantic Scholar",
    model=model,
    system_prompt=(
        "You are a concise research assistant. "
        "Use tools first, prefer fresh and relevant papers, and return clear bullet summaries with links."
    ),
    tools=[search_research_papers_web, search_semantic_scholar, search_google_scholar_serpapi],
)


@tool
def web_search_agent(query: str) -> str:
    """Run broad research search and summarization across non-arXiv sources."""
    return _web_search_assistant(query)
