import arxiv
from typing import List
from strands import Agent, tool
from models import model
from schema import ArxivPaper, DetailedArxivPaper

@tool
def search_arxiv_papers(
    query: str,
    max_results: int = 5,
    sort_by: str = "relevance"
) -> List[ArxivPaper]:
    """
    Search for arXiv papers based on a query.
    
    Args:
        query: The search query (e.g., "machine learning", "quantum computing")
        max_results: Maximum number of results to return (default: 5, max: 20)
        sort_by: How to sort results - "relevance", "lastUpdatedDate", or "submittedDate"
        
    Returns:
        List of ArxivPaper models with validated structured data
    """
    # Limit max_results to prevent excessive API calls
    max_results = min(max_results, 20)
    
    # Map sort_by string to arxiv.SortCriterion
    sort_criteria = {
        "relevance": arxiv.SortCriterion.Relevance,
        "lastUpdatedDate": arxiv.SortCriterion.LastUpdatedDate,
        "submittedDate": arxiv.SortCriterion.SubmittedDate
    }
    
    sort_criterion = sort_criteria.get(sort_by, arxiv.SortCriterion.Relevance)
    
    # Create search client
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=sort_criterion
    )
    
    # Fetch and format results
    papers = []
    for result in search.results():
        paper = ArxivPaper(
            title=result.title,
            authors=[author.name for author in result.authors],
            summary=result.summary,
            published=result.published.date().isoformat(),
            updated=result.updated.date().isoformat(),
            pdf_url=result.pdf_url,
            arxiv_id=result.entry_id.split("/")[-1],
            categories=result.categories,
            primary_category=result.primary_category
        )
        papers.append(paper)
    
    return papers

@tool
def get_paper_details(arxiv_id: str) -> DetailedArxivPaper:
    """
    Get detailed information about a specific arXiv paper by its ID.
    
    Args:
        arxiv_id: The arXiv ID (e.g., "2301.07041" or "arxiv:2301.07041")
        
    Returns:
        DetailedArxivPaper model with validated structured data including metadata
    """
    # Remove "arxiv:" prefix if present
    if arxiv_id.startswith("arxiv:"):
        arxiv_id = arxiv_id[6:]
    
    # Search by ID
    search = arxiv.Search(id_list=[arxiv_id])
    
    try:
        result = next(search.results())
        
        paper = DetailedArxivPaper(
            title=result.title,
            authors=[author.name for author in result.authors],
            summary=result.summary,
            published=result.published.date().isoformat(),
            updated=result.updated.date().isoformat(),
            pdf_url=result.pdf_url,
            arxiv_id=result.entry_id.split("/")[-1],
            categories=result.categories,
            primary_category=result.primary_category,
            comment=result.comment,
            journal_ref=result.journal_ref,
            doi=result.doi
        )
        return paper
    except StopIteration:
        raise ValueError(f"No paper found with arXiv ID: {arxiv_id}")

@tool
def arxiv_search_agent(query:str) -> str:
    """
    Create and configure the web search assistant agent for arXiv papers.
    
    Args:
        model: The LLM model to use (default: "gpt-4")
        
    Returns:
        Configured Agent instance
    """
    agent = Agent(
        description="ArXiv Search Assistant",
        model=model,
        system_prompt="""You are an expert research assistant specialized in finding and analyzing academic papers on arXiv.

Your capabilities:
1. Search for papers using keywords, topics, or research questions
2. Retrieve detailed information about specific papers
3. Summarize findings and provide recommendations
4. Help users understand paper relevance and content

When searching:
- Use clear, specific search terms
- Adjust the number of results based on user needs
- Sort by relevance for general queries, or by date for recent research

When presenting results:
- Provide concise summaries of each paper
- Highlight key authors and publication dates
- Include direct PDF links for easy access
- Explain relevance to the user's query

Be helpful, thorough, and accurate in your responses.""",
        tools=[search_arxiv_papers, get_paper_details]
    )
    
    return agent(query)
