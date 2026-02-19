# 🔬 Multi-Agent Research Assistant (arXiv + Web)

A clean, production-oriented **research assistant system** built with **Strands Agents** and a **Streamlit UI**.

It routes each user query to the right specialist:
- **arXiv agent** for arXiv-first paper discovery
- **Web search agent** for broader web-academic coverage via:
  - OpenAlex
  - Semantic Scholar
  - Google Scholar (via SerpAPI, optional)

---

## ✨ What this project actually does

This app helps users ask natural-language research questions and get structured, source-backed responses.

Typical use cases:
- Find recent papers on a topic
- Get arXiv-specific results quickly
- Discover additional references from non-arXiv web sources
- Summarize research trends with links

The system is intentionally kept **simple and high-performance**:
- Minimal but focused toolset
- Real API integrations (no placeholders)
- Typed schemas with Pydantic validation
- Multi-agent orchestration with explicit routing

---

## 🧠 Architecture at a glance

```text
User Query (Streamlit)
        │
        ▼
Research Orchestrator Agent
        │
        ├── arxiv_search_agent
        │     ├─ search_arxiv_papers
        │     └─ get_paper_details
        │
        └── web_search_agent
              ├─ search_research_papers_web (OpenAlex)
              ├─ search_semantic_scholar
              └─ search_google_scholar_serpapi (optional key)
```

Routing behavior:
- arXiv-specific intent → arXiv agent
- broader trends/web sources/citations intent → web agent
- mixed/comprehensive requests → may use both and synthesize

---

## 📁 Project structure

```text
Arxiv/
├── Dockerfile
├── pyproject.toml
├── uv.lock
├── README.md
└── src/
    ├── app.py
    ├── models.py
    ├── schema.py
    └── agents/
        ├── __init__.py
        ├── orchestrator.py
        ├── arxiv_search_assistant.py
        └── web_search_assistant.py
```

---

## 🚀 Quick start (local)

### 1) Prerequisites
- Python **3.13+**
- `uv` package manager
- OpenAI API key

Install `uv` if needed:

```bash
brew install uv
```

### 2) Install dependencies

```bash
uv sync
```

### 3) Configure environment

Create `.env` in project root:

```env
OPENAI_API_KEY=your_openai_api_key
# Optional (recommended for OpenAlex polite pool)
OPENALEX_EMAIL=you@example.com
# Optional (enables Google Scholar via SerpAPI)
SERPAPI_API_KEY=your_serpapi_key
```

### 4) Run the app

```bash
uv run streamlit run src/app.py
```

Open:
- http://localhost:8501

---

## 🐳 Docker usage

### Build

```bash
docker build -t research-asst .
```

### Run

```bash
docker run --env-file .env -p 8501:8501 research-asst
```

Open:
- http://localhost:8501

---

## 🔑 Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | Yes | LLM access used by agent reasoning |
| `OPENALEX_EMAIL` | No | OpenAlex polite-pool identification |
| `SERPAPI_API_KEY` (or `SERPAPI_KEY`) | No | Enables Google Scholar search tool |

Behavior without SerpAPI key:
- App still works fully with arXiv + OpenAlex + Semantic Scholar
- Google Scholar tool returns empty results gracefully

---

## 🧩 Agents and tools

### 1) `arxiv_search_agent`
Primary role: fast, focused arXiv retrieval.

Tools:
- `search_arxiv_papers(query, max_results=5, sort_by="relevance")`
- `get_paper_details(arxiv_id)`

### 2) `web_search_agent`
Primary role: broader web-academic coverage and concise synthesis.

Tools:
- `search_research_papers_web(...)` → OpenAlex
- `search_semantic_scholar(...)` → Semantic Scholar
- `search_google_scholar_serpapi(...)` → Google Scholar via SerpAPI

### 3) `research_orchestrator`
Primary role: route query to best specialist agent(s) and return unified answer.

---

## 💬 Example prompts you can ask in UI

- "Find recent arXiv papers on diffusion models"
- "What are recent transformer trends from web sources?"
- "Give me 3 papers with links on time-series transformers"
- "Compare recent arXiv and non-arXiv work on multimodal learning"
- "Show important papers and citation context for retrieval-augmented generation"

---

## ⚙️ Development workflow

### Run quick syntax check

```bash
".venv/bin/python" -m compileall src
```

### Run a quick orchestrator smoke test

```bash
".venv/bin/python" -c "import sys; sys.path.insert(0,'src'); from agents.orchestrator import research_orchestrator; print(research_orchestrator('List 2 recent transformer papers with links'))"
```

---

## 🔒 Notes and best practices

- Avoid committing `.env` to Git
- Keep API keys scoped and rotated
- For reproducible Docker builds, pin base/tool image tags (instead of `latest`)

---

## ✅ Current status summary

This project currently provides:
- Streamlit-based UI
- Working orchestrator + two specialist agents
- Real integrations for arXiv, OpenAlex, Semantic Scholar
- Optional SerpAPI-powered Google Scholar expansion
- Simplified, maintainable code path in `web_search_assistant.py`

If you want, next I can add a compact **“API response quality scoring + deduplication layer”** so cross-source results are ranked and cleaner before summarization.
