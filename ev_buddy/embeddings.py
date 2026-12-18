"""Step 3: turn text into numbers (vectors) using Jina."""


from langchain_community.embeddings import JinaEmbeddings

from ev_buddy import config 
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def get_embeddings_model():
    """Return a Jina embeddings model. 
    Reads JINA_API_KEY from the environment."""
    logger.info("Initializing embeddings model '%s'", config.EMBEDDING_MODEL_NAME)
    return JinaEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)