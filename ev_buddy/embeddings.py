
"""Step 3: Convert text into numerical vectors using Jina."""

from langchain_community.embeddings import JinaEmbeddings

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def get_embeddings_model():
    """Initialize and return the Jina embeddings model."""

    if not config.JINA_API_KEY:
        raise ValueError(
            "Missing JINA_API_KEY in environment variables."
        )

    logger.info(
        "Initializing Jina embeddings model: %s",
        config.EMBEDDING_MODEL_NAME
    )

    embeddings_model = JinaEmbeddings(
        jina_api_key=config.JINA_API_KEY,
        model_name=config.EMBEDDING_MODEL_NAME
    )

    logger.info("Jina embeddings model initialized successfully")

    return embeddings_model
