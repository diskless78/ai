"""Project settings, loaded from .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = ROOT_DIR / "data" / "raw"
SOURCES_FILE = ROOT_DIR / "data" / "sources.yaml"

load_dotenv(ROOT_DIR / ".env")

EMBEDDING_MODEL = "BAAI/bge-m3"
EMBEDDING_DIM = 1024
COLLECTION_NAME = "vn_history_hybrid"

MILVUS_URI = os.getenv("MILVUS_URI", "https://milvus.sit.centralretail.com.vn")
MILVUS_DB = os.getenv("MILVUS_DB", "history_vn")
MILVUS_USER = os.getenv("MILVUS_USER", "root")
MILVUS_PASSWORD = os.getenv("MILVUS_PASSWORD", "")
AI_ENDPOINT = os.getenv("AI_ENDPOINT", "")
AI_MODEL = os.getenv("AI_MODEL", "qwen4")
AI_API_KEY = os.getenv("AI_API_KEY", "")
APP_PASSWORD = os.getenv("APP_PASSWORD", "")
