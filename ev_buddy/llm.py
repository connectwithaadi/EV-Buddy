"""Step 6: connect to the LLM (the "brain" of the assistant)."""



"""Connect EV Buddy directly to Groq."""

from langchain_groq import ChatGroq

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def get_llm() -> ChatGroq:
    """Return a Groq chat model."""

    if not config.GROQ_API_KEY:
        raise ValueError("Missing GROQ_API_KEY in .env")

    logger.info("Initializing LLM directly through Groq")

    return ChatGroq(
        model=config.LLM_MODEL_NAME,
        api_key=config.GROQ_API_KEY,
        temperature=0,
    )
