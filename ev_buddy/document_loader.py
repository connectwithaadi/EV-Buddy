
"""Step 1: Load TXT and PDF documents from the data folder."""

from pathlib import Path

from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
)

from ev_buddy import config
from ev_buddy.logger import get_logger

logger = get_logger(__name__)


def load_document(file_path: str | None = None):
    """
    Load TXT and PDF documents.

    If file_path is provided, load that specific file.
    Otherwise, load all supported documents from DATA_DIR.
    """

    # Step 1: Identify documents to load
    if file_path:
        files = [Path(file_path)]
    else:
        data_dir = Path(config.DATA_DIR)

        if not data_dir.exists():
            raise FileNotFoundError(
                f"Data directory not found: {data_dir}"
            )

        files = sorted(
            file
            for file in data_dir.iterdir()
            if file.is_file()
            and file.suffix.lower()
            in config.SUPPORTED_DOCUMENT_EXTENSIONS
        )

    if not files:
        raise FileNotFoundError(
            "No supported TXT or PDF documents found."
        )

    documents = []

    # Step 2: Load each document
    for file in files:

        if not file.exists() or not file.is_file():
            raise FileNotFoundError(
                f"Document not found: {file}"
            )

        extension = file.suffix.lower()

        logger.info("Loading document: %s", file.name)

        # Step 3: Select appropriate document loader
        if extension == ".txt":

            loader = TextLoader(
                str(file),
                encoding="utf-8"
            )

        elif extension == ".pdf":

            loader = PyPDFLoader(str(file))

        else:
            logger.warning(
                "Unsupported document format: %s",
                file.name
            )
            continue

        # Step 4: Extract document content
        try:
            loaded_docs = loader.load()

            # Preserve source information
            for document in loaded_docs:
                document.metadata["source"] = file.name

            documents.extend(loaded_docs)

            logger.info(
                "Loaded %d document(s) from %s",
                len(loaded_docs),
                file.name
            )

        except Exception:
            logger.exception(
                "Failed to load document: %s",
                file.name
            )
            raise

    logger.info(
        "Total documents loaded: %d",
        len(documents)
    )

    return documents
