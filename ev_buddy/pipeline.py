
"""Build and run the EV Buddy RAG + Agentic assistant."""

from ev_buddy import config

from ev_buddy.agent import create_ev_agent
from ev_buddy.document_loader import load_document
from ev_buddy.llm import get_llm
from ev_buddy.splitter import split_into_chunks

# Import all EV tools
from ev_buddy.tools import create_ev_tools

from ev_buddy.guardrails import (
    REFUSAL_MESSAGE,
    check_input,
    check_output
)

from ev_buddy.vector_store import (
    build_vector_store,
    add_documents_to_vector_store,
    get_retriever,
    load_vector_store,
    vector_store_exists,
)

from ev_buddy.tracing import check_langsmith_tracing
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


# --------------------------------------------------
# DATA INGESTION
# --------------------------------------------------

def build_vector_store_for_document():
    """
    Load all supported TXT and PDF documents.

    Create a new Qdrant collection if it does not exist.
    Otherwise, add document chunks to the existing collection.
    """

    logger.info("Starting EV knowledge ingestion")

    # Step 1: Load all supported documents
    documents = load_document()

    if not documents:
        raise ValueError(
            "No EV documents found in the data directory."
        )

    logger.info(
        "Loaded %d document(s)",
        len(documents)
    )

    # Step 2: Split documents into chunks
    chunks = split_into_chunks(documents)

    if not chunks:
        raise ValueError(
            "Document splitting produced no chunks."
        )

    logger.info(
        "Created %d chunks from EV documents",
        len(chunks)
    )

    # Step 3: Check existing Qdrant collection
    if vector_store_exists():

        logger.info(
            "Existing Qdrant collection found. "
            "Connecting to existing vector store."
        )

        vector_store = load_vector_store()

        # Step 4: Add new document chunks
        vector_store = add_documents_to_vector_store(
            vector_store,
            chunks
        )

        logger.info(
            "EV knowledge collection updated successfully"
        )

    else:

        logger.info(
            "Qdrant collection not found. "
            "Creating a new vector store."
        )

        # Step 5: Create new vector store
        vector_store = build_vector_store(chunks)

        logger.info(
            "EV knowledge vector store created successfully"
        )

    return vector_store


# --------------------------------------------------
# AGENT INITIALIZATION
# --------------------------------------------------

def build_ev_buddy():
    """Initialize EV Buddy with RAG and intelligent tools."""

    logger.info("Building EV Buddy")

    # Step 1: Validate API keys
    config.check_api_keys()

    # Step 2: Check LangSmith tracing
    check_langsmith_tracing()

    # Step 3: Build or update knowledge base
    vector_store = build_vector_store_for_document()

    # Step 4: Create retriever
    retriever = get_retriever(vector_store)

    # Step 5: Register all EV tools
    tools = create_ev_tools(retriever)

    logger.info(
        "Registered EV tools: %s",
        [tool.name for tool in tools]
    )

    # Step 6: Initialize LLM
    llm = get_llm()

    # Step 7: Create agent
    agent = create_ev_agent(llm, tools)

    logger.info(
        "EV Buddy is ready with %d tools",
        len(tools)
    )

    return agent


# --------------------------------------------------
# USER QUERY
# --------------------------------------------------

def ask(
    agent,
    question: str,
    vehicle_context: dict | None = None
) -> str:
    """Process a user query with optional vehicle and regional context."""

    logger.info("User question: %s", question)

    context_lines = []

    if vehicle_context:

        context_labels = {
            "country": "Country/Region",
            "vehicle_make": "Vehicle make",
            "vehicle_model": "Vehicle model",
            "vehicle_year": "Vehicle year",
            "distance_unit": "Distance unit",
            "consumption_unit": "Energy consumption unit",
            "temperature_unit": "Temperature unit",
            "currency": "Preferred currency",
        }

        for key, label in context_labels.items():

            value = vehicle_context.get(key)

            if value and str(value).strip():

                context_lines.append(
                    f"{label}: {str(value).strip()}"
                )

    context_block = ""

    if context_lines:

        context_block = (
            "\n\nUSER-PROVIDED VEHICLE AND REGIONAL CONTEXT:\n"
            + "\n".join(context_lines)
            + "\n\nUse this context when relevant. "
            "Do not assume missing vehicle specifications or regional facts. "
            "Ask for clarification when necessary."
        )

    user_message = question + context_block

    # Step 1: Validate user input
    input_is_safe, reason = check_input(user_message)

    if not input_is_safe:

        logger.warning(
            "Input blocked: %s",
            reason
        )

        return REFUSAL_MESSAGE

    # Step 2: Invoke EV Buddy agent
    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_message
            }
        ]
    })

    answer = response["messages"][-1].content

    # Step 3: Validate agent output
    output_is_safe, reason = check_output(answer)

    if not output_is_safe:

        logger.warning(
            "Output blocked: %s",
            reason
        )

        return REFUSAL_MESSAGE

    logger.info("EV Buddy response generated")

    return answer
