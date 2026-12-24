
"""Store EV knowledge embeddings in Qdrant Cloud."""

import hashlib
import uuid

from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from ev_buddy import config
from ev_buddy.embeddings import get_embeddings_model
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def _generate_chunk_ids(chunks):
    """
    Generate deterministic IDs for document chunks.

    Same source, page and content will always produce
    the same ID, helping prevent duplicate records.
    """

    chunk_ids = []

    for chunk in chunks:

        source = chunk.metadata.get("source", "")
        page = chunk.metadata.get("page", "")

        unique_content = (
            f"{source}|{page}|{chunk.page_content}"
        )

        content_hash = hashlib.sha256(
            unique_content.encode("utf-8")
        ).hexdigest()

        chunk_id = str(
            uuid.uuid5(uuid.NAMESPACE_DNS, content_hash)
        )

        chunk_ids.append(chunk_id)

    return chunk_ids


def build_vector_store(chunks):
    """Create a Qdrant collection and upload EV knowledge chunks."""

    if not chunks:
        raise ValueError(
            "Cannot build vector store: no chunks provided."
        )

    logger.info(
        "Embedding %d chunks for collection '%s'",
        len(chunks),
        config.QDRANT_COLLECTION_NAME,
    )

    embeddings_model = get_embeddings_model()

    chunk_ids = _generate_chunk_ids(chunks)

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings_model,
        ids=chunk_ids,
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )

    logger.info(
        "EV knowledge uploaded successfully: %d chunks",
        len(chunks)
    )

    return vector_store


def load_vector_store():
    """Connect to an existing EV knowledge collection."""

    logger.info(
        "Connecting to Qdrant collection '%s'",
        config.QDRANT_COLLECTION_NAME
    )

    embeddings_model = get_embeddings_model()

    vector_store = QdrantVectorStore.from_existing_collection(
        embedding=embeddings_model,
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )

    logger.info("Connected to existing Qdrant collection")

    return vector_store


def add_documents_to_vector_store(vector_store, chunks):
    """
    Add or update document chunks in an existing Qdrant collection.

    Deterministic IDs ensure that identical chunks are updated
    instead of creating duplicate records.
    """

    if not chunks:
        logger.warning("No new chunks available for ingestion.")
        return vector_store

    chunk_ids = _generate_chunk_ids(chunks)

    logger.info(
        "Adding/updating %d chunks in Qdrant collection '%s'",
        len(chunks),
        config.QDRANT_COLLECTION_NAME
    )

    vector_store.add_documents(
        documents=chunks,
        ids=chunk_ids
    )

    logger.info(
        "Successfully added/updated %d chunks in Qdrant",
        len(chunks)
    )

    return vector_store


def vector_store_exists() -> bool:
    """Check whether the EV knowledge collection exists."""

    client = QdrantClient(
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY
    )

    try:
        exists = client.collection_exists(
            config.QDRANT_COLLECTION_NAME
        )

        logger.info(
            "Qdrant collection exists: %s",
            exists
        )

        return exists

    finally:
        client.close()


def get_retriever(
    vector_store,
    k: int = config.TOP_K_RESULTS
):
    """Create an EV knowledge retriever."""

    logger.info(
        "Creating EV retriever with top_k=%d",
        k
    )

    return vector_store.as_retriever(
        search_kwargs={"k": k}
    )
