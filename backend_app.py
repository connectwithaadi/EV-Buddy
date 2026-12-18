
"""FastAPI backend for EV Buddy on Vercel."""

from functools import lru_cache
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ev_buddy.pipeline import ask, build_ev_buddy
from ev_buddy.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title="EV Buddy API",
    description="AI-powered Global Electric Vehicle Assistant",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://ev-buddy-delta.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)
    vehicle_context: dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    answer: str
    status: str = "success"


@lru_cache(maxsize=1)
def get_agent():
    """Initialize and reuse agent within a serverless instance."""
    logger.info("Initializing EV Buddy agent...")
    return build_ev_buddy()


@app.get("/")
def root():
    return {
        "application": "EV Buddy API",
        "status": "running",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "EV Buddy",
        "agent_initialized": get_agent.cache_info().currsize > 0,
    }


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    logger.info("Chat request received")

    try:
        agent = get_agent()

        answer = ask(
            agent,
            question,
            vehicle_context=request.vehicle_context,
        )

        return ChatResponse(answer=answer)

    except Exception:
        logger.exception("EV Buddy API chat failed")

        raise HTTPException(
            status_code=500,
            detail="EV Buddy could not process your request.",
        )
