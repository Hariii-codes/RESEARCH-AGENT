from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel
from graph.graph import build_graph
import json
import asyncio

app = FastAPI(title="Research Intelligence Agent API")

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Build the research graph
graph = build_graph()


class QueryRequest(BaseModel):
    query: str
    max_replans: int = 2


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Research Intelligence Agent API",
        "version": "1.0.0",
        "endpoints": {
            "POST /research/stream": "Stream research results via SSE",
            "GET /health": "Health check"
        }
    }


@app.post("/research/stream")
async def research_stream_post(request: QueryRequest):
    return await research_stream_impl(request.query, request.max_replans)


@app.get("/research/stream")
async def research_stream_get(query: str, max_replans: int = 2):
    return await research_stream_impl(query, max_replans)


async def research_stream_impl(query: str, max_replans: int):
    """
    Stream research results via Server-Sent Events (SSE).

    The graph executes and emits events as each node runs.
    Events include:
    - Node execution status (running, done, error)
    - Final complete report with sections and citations
    """
    async def event_generator():
        try:
            initial_state = {
                "user_query": query,
                "sub_questions": [],
                "search_results": [],
                "extracted_facts": [],
                "synthesis": "",
                "contradictions": [],
                "confidence_score": 0.0,
                "coverage_gaps": [],
                "needs_replan": False,
                "replan_count": 0,
                "report": [],
                "overall_confidence": 0.0,
                "events": [],
            }

            seen_events = 0

            # Stream graph execution
            async for chunk in graph.astream(initial_state, stream_mode="values"):
                # Emit new events
                new_events = chunk.get("events", [])[seen_events:]
                for event in new_events:
                    yield {
                        "event": "message",
                        "data": json.dumps(event)
                    }
                    seen_events += 1

                # Check for completion (has report)
                if chunk.get("report"):
                    report_data = {
                        "type": "complete",
                        "report": [s.model_dump() if hasattr(s, 'model_dump') else s for s in chunk["report"]],
                        "confidence": chunk.get("overall_confidence", 0.0),
                        "contradictions": [c.model_dump() if hasattr(c, 'model_dump') else c for c in chunk.get("contradictions", [])],
                        "synthesis": chunk.get("synthesis", "")
                    }
                    print(f"🎉 SENDING COMPLETE EVENT with {len(report_data['report'])} sections")
                    yield {
                        "event": "complete",
                        "data": json.dumps(report_data)
                    }
                    break

        except Exception as e:
            error_event = {
                "type": "error",
                "message": f"Research execution failed: {str(e)}"
            }
            yield {
                "event": "error",
                "data": json.dumps(error_event)
            }

    return EventSourceResponse(event_generator())


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "research-agent-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
