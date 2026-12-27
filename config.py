import os

from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


def positive_int(name, default):

    value = int(
        os.getenv(name, str(default))
    )

    if value < 1:

        raise ValueError(
            f"{name} must be a positive integer"
        )

    return value


def resolve_path(name, default):

    path = Path(
        os.getenv(name, default)
    )

    if not path.is_absolute():

        path = BASE_DIR / path

    return path.resolve()


# Ollama configuration
MODEL_NAME = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)


# Database configuration
CHROMA_DB_PATH = resolve_path(
    "CHROMA_DB_PATH",
    "./chroma_db"
)


# Investigation configuration
RAG_TOP_K = positive_int(
    "RAG_TOP_K", 3
)

MAX_BODY_CHARS = positive_int(
    "MAX_BODY_CHARS", 3500
)

MAX_CLASSIFICATION_ATTEMPTS = positive_int(
    "MAX_CLASSIFICATION_ATTEMPTS", 2
)

MAX_ANALYZED_URLS = positive_int(
    "MAX_ANALYZED_URLS", 5
)


# Model configuration
MODEL_CONTEXT_SIZE = positive_int(
    "MODEL_CONTEXT_SIZE", 4096
)

CLASSIFICATION_MAX_TOKENS = positive_int(
    "CLASSIFICATION_MAX_TOKENS", 512
)

TOOL_SELECTION_MAX_TOKENS = positive_int(
    "TOOL_SELECTION_MAX_TOKENS", 256
)


# Logging configuration
LOG_LEVEL = os.getenv(
    "LOG_LEVEL", "INFO"
).upper()

LOG_FILE = resolve_path(
    "LOG_FILE",
    "./logs/agent.log"
)