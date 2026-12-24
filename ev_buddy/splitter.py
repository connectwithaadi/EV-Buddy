
"""Step 2: Split documents into small, searchable chunks."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def split_into_chunks(documents):
    """Split TXT and PDF documents into overlapping chunks."""

    if not documents:
        logger.warning("No documents received for splitting.")
        return []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )

    # Split documents while preserving metadata
    chunks = text_splitter.split_documents(documents)

    if not chunks:
        logger.warning("No chunks generated from documents.")
        return []

    logger.info(
        "Successfully split %d document(s) into %d chunk(s)",
        len(documents),
        len(chunks)
    )

    return chunks
