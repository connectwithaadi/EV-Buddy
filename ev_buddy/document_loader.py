
"""Step 1: Load TXT and PDF documents from the data folder."""

from pathlib import Path

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
)

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


SUPPORTED_EXTENSIONS = {".txt", ".pdf"}


def load_document(file_path: str = None):
    """
    Load TXT and PDF documents.

    If file_path is provided, load that specific file.
    Otherwise, load all supported documents from the data folder.
    """

    data_dir = Path(config.DATA_FILE_PATH).parent

    # Load a specific file or all files from data directory
    if file_path:
        files = [Path(file_path)]
    else:
        files = [
            file
            for file in data_dir.iterdir()
            if file.is_file()
            and file.suffix.lower() in SUPPORTED_EXTENSIONS
        ]

    documents = []

    for file in files:

        logger.info("Loading document: %s", file.name)

        extension = file.suffix.lower()

        if extension == ".txt":
            loader = TextLoader(
                str(file),
                encoding="utf-8"
            )

        elif extension == ".pdf":
            loader = PyPDFLoader(str(file))

        else:
            logger.warning(
                "Unsupported file format: %s",
                file.name
            )
            continue

        loaded_docs = loader.load()
        documents.extend(loaded_docs)

        logger.info(
            "Loaded %d document(s) from %s",
            len(loaded_docs),
            file.name
        )

    logger.info("Total documents loaded: %d", len(documents))

    return documents
