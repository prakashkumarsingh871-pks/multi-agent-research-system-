#Multi-agent-research-system 

**Research.Ai** is a multi-agent research system. Give it a topic and a pipeline of AI agents searches the web, reads a source in depth, writes a structured report, and then critiques that report for quality and accuracy. Progress is streamed live to a web interface.

Built with **LangChain**, **Google Gemini**, **Tavily**, and **FastAPI**.

---

## How It Works

Research.Ai runs your topic through a four-stage pipeline:

| Step | Component | What it does |
|------|-----------|--------------|
| 1 | **Search Agent** | Queries the web through Tavily and collects titles, URLs, and snippets |
| 2 | **Reader Agent** | Picks the most relevant URL from the search results and scrapes its content |
| 3 | **Writer Chain** | Synthesizes the search and scraped data into a structured research report |
| 4 | **Critic Chain** | Evaluates the report and returns a score, strengths, weaknesses, factual concerns, and a verdict (`APPROVED` / `NEEDS REVISION`) |

```
Topic ──► Search Agent ──► Reader Agent ──► Writer Chain ──► Critic Chain ──► Report + Feedback
           (Tavily)        (scraper)         (Gemini)         (Gemini)
```

## Features

- Multi-agent workflow (two tool-using agents plus two prompt chains)
- Live step-by-step progress streamed to the browser via Server-Sent Events (SSE)
- Automated critique of every generated report
- Simple FastAPI backend with a status endpoint
- Can also be run directly from the command line

## Project Structure

```
Research.Ai/
├── app.py            # FastAPI server (web UI + streaming API)
├── agent.py          # LLM setup, search/reader agents, writer and critic chains
├── pipeline.py       # Orchestrates the 4-step research pipeline
├── tools.py          # Tools: web_search (Tavily) and scrape_url (BeautifulSoup)
├── static/
│   ├── index.html    # Frontend
│   └── style.css     # Styles
├── requirements.txt  # Python dependencies
└── .env              # API keys (not committed)
```

> `app.py` serves the frontend from the `static/` folder, so make sure `index.html` and `style.css` are placed there.


## Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows (PowerShell)
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

`GOOGLE_API_KEY` is also accepted in place of `GEMINI_API_KEY`.

> Never commit your `.env` file. Add it to `.gitignore`.

## Usage

### Web app

```bash
python app.py
```


### Command line

```bash
python pipeline.py
```

You will be prompted for a topic, and each step's output is printed to the terminal.

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serves the web interface |
| `GET` | `/api/status` | Returns app name, active model, API key availability, and pipeline stages |
| `POST` | `/api/research/stream` | Runs the pipeline and streams events (SSE) |

### Example request

```bash
curl -N -X POST http://127.0.0.1:8000/api/research/stream \
  -H "Content-Type: application/json" \
  -d '{"topic": "Recent advances in battery technology"}'
```

### Stream events

Each event is a JSON object sent as `data: {...}`:

```jsonc
// Progress update
{ "type": "step", "step": 1, "status": "running", "detail": "...", "timestamp": "14:32:10" }

// Final result
{ "type": "result", "topic": "...", "duration_seconds": 42.1,
  "state": { "search_result": "...", "scraped_content": "...", "report": "...", "feedback": "..." } }

// Error
{ "type": "error", "message": "..." }
```

## Tech Stack

- **LLM:** Google Gemini via `langchain-google-genai`
- **Agents & chains:** LangChain (`create_agent`, LCEL prompts)
- **Web search:** Tavily
- **Scraping:** Requests + BeautifulSoup
- **Backend:** FastAPI + Uvicorn
- **Frontend:** HTML / CSS / JavaScript

## Limitations

- The reader agent scrapes only **one** source, and the scraped text is truncated (300 characters), so report depth is limited by the amount of source content.
- The search tool returns a maximum of 2 results per query.
- The critic only reports feedback; it does not automatically trigger a revision of the report.
- Some sites block scrapers or require JavaScript, in which case scraping may fail.

## Roadmap Ideas

- Scrape multiple sources and combine them
- Add an automatic revise-and-resubmit loop based on critic feedback
- Export reports as PDF / Markdown
- Include source citations in the final report

## Contributing

Contributions, issues, and feature requests are welcome. Feel free to open an issue or submit a pull request.

