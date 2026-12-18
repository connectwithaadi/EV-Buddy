
"""Store EV knowledge embeddings in Qdrant Cloud."""

from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from ev_buddy import config
from ev_buddy.embeddings import get_embeddings_model
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def build_vector_store(chunks):
    """Embed EV knowledge chunks and upload to Qdrant."""

    logger.info(
        "Embedding %d chunks for collection '%s'",
        len(chunks),
        config.QDRANT_COLLECTION_NAME,
    )

    embeddings_model = get_embeddings_model()

    vector_store = QdrantVectorStore.from_documents(
        chunks,
        embedding=embeddings_model,
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )

    logger.info("EV knowledge uploaded successfully")

    return vector_store


def load_vector_store():
    """Connect to existing EV knowledge collection."""

    logger.info(
        "Connecting to Qdrant collection '%s'",
        config.QDRANT_COLLECTION_NAME
    )

    embeddings_model = get_embeddings_model()

    return QdrantVectorStore.from_existing_collection(
        embedding=embeddings_model,
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY,
        collection_name=config.QDRANT_COLLECTION_NAME,
    )


def vector_store_exists() -> bool:
    """Check whether EV collection exists."""

    client = QdrantClient(
        url=config.QDRANT_URL,
        api_key=config.QDRANT_API_KEY
    )

    return client.collection_exists(
        config.QDRANT_COLLECTION_NAME
    )


def get_retriever(vector_store, k: int = config.TOP_K_RESULTS):
    """Create EV knowledge retriever."""

    logger.info("Creating EV retriever with top_k=%d", k)

    return vector_store.as_retriever(
        search_kwargs={"k": k}
    )
