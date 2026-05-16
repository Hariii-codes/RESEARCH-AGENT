# Research Intelligence Agent

A production-ready multi-agent research system built with LangGraph, FastAPI, and Next.js. Submit a research question and watch as autonomous agents decompose it, search the web in parallel, extract structured facts, synthesize findings, critique their own output, and deliver a comprehensive report with citations and confidence scores.

## Features

- **Multi-Agent Architecture**: Six specialized agents (Planner, Search, Extractor, Synthesizer, Critic, Reporter) working in concert
- **Live Graph Visualization**: Watch agents execute in real-time with a dynamic ReactFlow graph
- **Parallel Web Search**: Multiple search agents run simultaneously for faster results
- **Self-Critiquing System**: The critic agent evaluates research quality and triggers re-planning if confidence is low
- **Structured Reports**: Get organized sections with per-section confidence scores and clickable citations
- **Contradiction Detection**: Automatic identification of conflicting information between sources
- **Server-Sent Events**: Real-time streaming of execution status to the frontend

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     User Research Query                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PLANNER AGENT                                │
│  Decomposes query into 3-5 specific sub-questions               │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
         ▼               ▼               ▼
┌─────────────┐   ┌─────────────┐   ┌─────────────┐
│  SEARCH 1   │   │  SEARCH 2   │   │  SEARCH 3   │
│  (Parallel) │   │  (Parallel) │   │  (Parallel) │
└──────┬──────┘   └──────┬──────┘   └──────┬──────┘
         │               │               │
         └───────────────┼───────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   EXTRACTOR AGENT                               │
│  Pulls structured facts with quotes and confidence scores       │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                  SYNTHESIZER AGENT                              │
│  Integrates findings into coherent narrative                    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     CRITIC AGENT                                │
│  Evaluates quality, decides if re-planning needed               │
└────────────────────────┬────────────────────────────────────────┘
                         │
            ┌────────────┴────────────┐
            │ Low Confidence?         │
            ▼                         │
     ┌──────────────┐                 │
     │  Re-plan     │                 │
     │  (max 2x)    │                 │
     └──────┬───────┘                 │
            │                         │
            └────────────┬────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   REPORTER AGENT                                │
│  Generates structured report with sections and citations        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Final Research Report                           │
│  • Executive Summary                                            │
│  • Key Findings                                                 │
│  • Areas of Debate/Uncertainty                                  │
│  • Confidence Scores per Section                                │
│  • Clickable Citations                                          │
│  • Contradiction Highlights                                     │
└─────────────────────────────────────────────────────────────────┘
```

## Tech Stack

### Backend
- **LangGraph**: Agent orchestration and state management
- **Ollama**: Local LLM inference (Qwen 3.5 9B)
- **FastAPI**: Async API server with SSE support
- **DuckDuckGo**: Free web search (no API key needed)
- **Pydantic**: Data validation

### Frontend
- **Next.js 14**: React framework with App Router
- **ReactFlow**: Interactive graph visualization
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Utility-first styling
- **Server-Sent Events**: Real-time updates

## Project Structure

```
research-agent/
├── backend/
│   ├── main.py                  # FastAPI app, SSE endpoint
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── state.py             # AgentState TypedDict
│   │   ├── nodes.py             # All agent node functions
│   │   ├── edges.py             # Conditional edge logic
│   │   └── graph.py             # LangGraph graph assembly
│   ├── tools/
│   │   ├── __init__.py
│   │   └── search.py            # DuckDuckGo search wrapper
│   ├── prompts/
│   │   └── prompts.py           # All system prompts
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── page.tsx             # Main UI
│   │   ├── layout.tsx           # Root layout
│   │   └── globals.css          # Global styles
│   ├── components/
│   │   ├── AgentGraph.tsx       # ReactFlow live graph
│   │   ├── QueryInput.tsx       # Search input component
│   │   └── ReportView.tsx       # Final report renderer
│   ├── lib/
│   │   ├── types.ts             # Shared TypeScript types
│   │   └── utils.ts             # Utility functions
│   ├── package.json
│   ├── tailwind.config.ts
│   └── .env.local.example
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- Ollama installed ([Download here](https://ollama.com/))

### Backend Setup

1. Install and start Ollama:
```bash
# Install Ollama from https://ollama.com/
# Pull the model
ollama pull qwen3.5:9b
# Start Ollama server
ollama serve
```

2. Navigate to the backend directory:
```bash
cd research-agent/backend
```

3. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Create environment file:
```bash
cp .env.example .env
```

6. Start the backend server:
```bash
python main.py
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd research-agent/frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create environment file:
```bash
cp .env.local.example .env.local
```

4. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. Open your browser and navigate to `http://localhost:3000`
2. Enter a research question in the search bar (or try an example)
3. Watch the agent graph light up as each agent executes
4. View the final report with confidence scores and citations

### Example Queries
- "What are the latest developments in quantum computing?"
- "How does CRISPR gene editing work?"
- "What is the current state of AI regulation in the EU?"
- "Compare the approaches to carbon pricing in different countries"

## API Endpoints

### POST `/research/stream`
Stream research results via Server-Sent Events.

**Request:**
```json
{
  "query": "Your research question here"
}
```

**Response (SSE stream):**
```json
{"node": "planner_node", "status": "running", "message": "Planning research..."}
{"node": "search_node", "status": "running", "message": "Searching: ..."}
...
{"type": "complete", "report": [...], "confidence": 0.82}
```

### GET `/health`
Health check endpoint.

## Demo Differentiation Features

These features make the demo stand out:

✅ **Live graph visualization** - Nodes light up in real-time as agents execute
✅ **Parallel search execution** - All search nodes fire simultaneously
✅ **Confidence scoring** - Critic node shows confidence evaluation in real-time
✅ **Re-plan loops** - If confidence is low, the re-plan arrow activates
✅ **Per-section confidence** - Each report section has its own confidence score
✅ **Clickable citations** - All sources are linked and accessible
✅ **Contradiction detection** - Conflicting information is explicitly surfaced
✅ **Fast execution** - Complete pipeline runs in under 60 seconds

## Deployment

### Backend Deployment

#### Vercel (Serverless)
1. Install Vercel CLI: `npm i -g vercel`
2. Deploy: `vercel` in the backend directory
3. Set environment variables in Vercel dashboard

#### Railway
1. Create a new project on Railway
2. Connect your GitHub repository
3. Configure environment variables
4. Deploy automatically on push

### Frontend Deployment

#### Vercel
1. Install Vercel CLI: `npm i -g vercel`
2. Deploy: `vercel` in the frontend directory
3. Set `NEXT_PUBLIC_BACKEND_URL` to your deployed backend URL

## Troubleshooting

### Backend Issues

**Problem**: "Module not found" errors
**Solution**: Make sure you've activated the virtual environment and installed requirements

**Problem**: Search returns no results
**Solution**: Check your internet connection and DuckDuckGo availability

**Problem**: LLM timeouts
**Solution**: Make sure Ollama is running with `ollama serve` and model is pulled

### Frontend Issues

**Problem**: SSE connection fails
**Solution**: Ensure backend is running and check NEXT_PUBLIC_BACKEND_URL

**Problem**: Graph not rendering
**Solution**: Clear browser cache and try a different browser

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this project for learning and building.

## Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph)
- Powered by [Ollama](https://ollama.com/) with Qwen 3.5
- Search powered by [DuckDuckGo](https://duckduckgo.com/)
- Graph visualization with [ReactFlow](https://reactflow.dev/)
