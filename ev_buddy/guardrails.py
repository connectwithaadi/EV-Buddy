"""Safety and scope guardrails for EV Buddy."""

import json
import re

from langchain_groq import ChatGroq

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


# --------------------------------------------------
# REFUSAL MESSAGES
# --------------------------------------------------

REFUSAL_MESSAGE = (
    "I cannot safely assist with that request. "
    "Please consult your vehicle manufacturer or a qualified EV technician."
)

OUT_OF_SCOPE_MESSAGE = (
    "I'm EV Buddy, an electric vehicle assistance assistant. "
    "I can help with EV knowledge, battery information, charging guidance, "
    "vehicle specifications, and range calculations. However, I cannot resolve "
    "subscription, payment, refund, booking, or customer service disputes "
    "involving third-party charging providers. Please contact the concerned "
    "provider's customer support for assistance."
)


# --------------------------------------------------
# GUARDRAIL LLM
# --------------------------------------------------

_guard_llm = ChatGroq(
    model=config.GUARD_MODEL_NAME,
    temperature=0,
    max_tokens=512,
    reasoning_effort="low",
    reasoning_format="hidden",
    model_kwargs={"response_format": {"type": "json_object"}},
)


# --------------------------------------------------
# INPUT POLICY
# --------------------------------------------------
