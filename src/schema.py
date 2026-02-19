from typing import Optional, List, Dict
from datetime import date
from pydantic import BaseModel, Field, field_validator, HttpUrl
from enum import Enum

# -------------------- Enums --------------------

class Source(str, Enum):
    semantic_scholar = "semantic_scholar"
    openalex = "openalex"
    google_scholar = "google_scholar"
    crossref = "crossref"
    web = "web"


class ArxivPaper(BaseModel):
    """Base model for arXiv paper information."""
    
    title: str = Field(..., description="Paper title", min_length=1)
    authors: List[str] = Field(..., description="List of author names", min_length=1)
    summary: str = Field(..., description="Paper abstract/summary", min_length=1)
    published: str = Field(..., description="Publication date in YYYY-MM-DD format")
    updated: str = Field(..., description="Last update date in YYYY-MM-DD format")
    pdf_url: HttpUrl
    arxiv_id: str = Field(..., description="ArXiv identifier (e.g., '2301.07041')")
    categories: List[str] = Field(..., description="List of arXiv categories", min_length=1)
    primary_category: str = Field(..., description="Primary arXiv category")
    
    @field_validator('arxiv_id')
    @classmethod
    def validate_arxiv_id(cls, v: str) -> str:
        """Validate arXiv ID format."""
        if not v or len(v) < 5:
            raise ValueError(f"Invalid arXiv ID: {v}")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Attention Is All You Need",
                "authors": ["Ashish Vaswani", "Noam Shazeer"],
                "summary": "The dominant sequence transduction models...",
                "published": "2017-06-12",
                "updated": "2017-06-12",
                "pdf_url": "https://arxiv.org/pdf/1706.03762",
                "arxiv_id": "1706.03762",
                "categories": ["cs.CL", "cs.LG"],
                "primary_category": "cs.CL"
            }
        }


class DetailedArxivPaper(ArxivPaper):
    """Extended model with additional paper metadata."""
    
    comment: Optional[str] = Field(None, description="Author comments about the paper")
    journal_ref: Optional[str] = Field(None, description="Journal reference if published")
    doi: Optional[str] = Field(None, description="Digital Object Identifier")

# ==================== Web Search Models ====================

class WebSearchResult(BaseModel):
    title: str = Field(..., min_length=1)
    url: HttpUrl
    snippet: str = Field(..., min_length=1)
    source: Source = Field(default=Source.web)
    published_date: Optional[date] = None
    score: Optional[float] = Field(None, ge=0.0, le=1.0)


class ScholarlyPaper(BaseModel):
    title: str = Field(..., min_length=1)
    authors: List[str] = Field(default_factory=list)
    abstract: Optional[str] = None
    year: Optional[int] = Field(None, ge=1900, le=2100)
    venue: Optional[str] = None

    url: HttpUrl
    pdf_url: Optional[HttpUrl] = None
    doi: Optional[str] = None
    arxiv_id: Optional[str] = None

    citation_count: Optional[int] = Field(None, ge=0)
    source: Source
    paper_id: Optional[str] = None  # source-specific id (Semantic Scholar, OpenAlex, SerpAPI result_id)
    keywords: List[str] = Field(default_factory=list)

    class Config:
        json_schema_extra = {
            "example": {
                "title": "BERT: Pre-training of Deep Bidirectional Transformers",
                "authors": ["Jacob Devlin", "Ming-Wei Chang"],
                "abstract": "We introduce a new language representation model...",
                "year": 2019,
                "venue": "NAACL",
                "url": "https://aclanthology.org/N19-1423/",
                "pdf_url": "https://aclanthology.org/N19-1423.pdf",
                "doi": "10.18653/v1/N19-1423",
                "arxiv_id": None,
                "citation_count": 50000,
                "source": "semantic_scholar",
                "paper_id": "df2b0e26d0599ce3e70df8a9da02e51594e0e992",
                "keywords": ["NLP", "transformers", "language models"],
            }
        }
