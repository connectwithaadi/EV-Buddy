
"""FastAPI backend for EV Buddy React frontend."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from ev_buddy.pipeline import ask, build_ev_buddy
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


# --------------------------------------------------
# AGENT LIFECYCLE
# --------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize EV Buddy once when the API starts."""

    logger.info("Initializing EV Buddy API...")

    try:
        app.state.agent = build_ev_buddy()
        logger.info("EV Buddy API initialized successfully")

    except Exception:
        logger.exception("EV Buddy initialization failed")
        raise

    yield

    logger.info("EV Buddy API shutting down")


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="EV Buddy API",
    description="AI-powered Global Electric Vehicle Assistant",
    version="1.0.0",
    lifespan=lifespan,
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://ev-buddy-delta.vercel.app",
        "https://ev-buddy-three.vercel.app",
],
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# REQUEST / RESPONSE SCHEMAS
# --------------------------------------------------

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)

    vehicle_context: dict[str, Any] = Field(
        default_factory=dict
    )


class ChatResponse(BaseModel):
    answer: str
    status: str = "success"


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "EV Buddy",
        "agent_initialized": hasattr(app.state, "agent"),
    }


# --------------------------------------------------
# CHAT ENDPOINT
# --------------------------------------------------

@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    logger.info("API chat request received")

    try:
        answer = ask(
            app.state.agent,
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
