
"""Create the EV Buddy agent."""

from langchain.agents import create_agent

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def create_ev_agent(llm, tools):
    """Create the EV Buddy agent with registered EV tools."""

    logger.info("Creating EV Buddy agent with %d tool(s)", len(tools))

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=config.SYSTEM_PROMPT
    )

    logger.info("EV Buddy agent ready")
    return agent
    