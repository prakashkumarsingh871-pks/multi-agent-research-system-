import json
import os
import queue
import threading
import time
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent import llm
from pipeline import run_research_pipeline

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Research.Ai")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ResearchRequest(BaseModel):
    topic: str


@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/status")
def get_status():
    model_name = getattr(llm, "model", "unknown")
    return {
        "app": "Research.Ai",
        "model": model_name,
        "keys": {
            "gemini": bool(os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")),
            "tavily": bool(os.getenv("TAVILY_API_KEY")),
        },
        "stages": [
            {"step": 1, "name": "Search Agent", "description": "Queries web sources via Tavily"},
            {"step": 2, "name": "Reader Agent", "description": "Scrapes relevant URL content"},
            {"step": 3, "name": "Writer Chain", "description": "Synthesizes structured report"},
            {"step": 4, "name": "Critic Chain", "description": "Evaluates quality and accuracy"},
        ],
    }


@app.post("/api/research/stream")
def stream_research(payload: ResearchRequest):
    topic = payload.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Research topic cannot be empty.")

    event_queue: queue.Queue[dict | None] = queue.Queue()

    def on_step(step: int, status: str, detail: str) -> None:
        event_queue.put({
            "type": "step",
            "step": step,
            "status": status,
            "detail": detail,
            "timestamp": time.strftime("%H:%M:%S"),
        })

    def worker() -> None:
        started_at = time.time()
        try:
            state = run_research_pipeline(topic, on_step=on_step)
            duration = round(time.time() - started_at, 1)
            event_queue.put({
                "type": "result",
                "topic": topic,
                "duration_seconds": duration,
                "state": state,
            })
        except Exception as exc:
            event_queue.put({
                "type": "error",
                "message": str(exc),
            })
        finally:
            event_queue.put(None)

    threading.Thread(target=worker, daemon=True).start()

    def event_stream():
        while True:
            item = event_queue.get()
            if item is None:
                break
            yield f"data: {json.dumps(item)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
