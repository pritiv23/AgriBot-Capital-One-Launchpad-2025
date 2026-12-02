"""Central configuration. Secrets come from a .env file (see .env.example)."""
import os
from dotenv import load_dotenv

load_dotenv()

# --- LLM (Groq) ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# Check https://console.groq.com/docs/models for current model names.
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")      # answers + tool calling
GROQ_FAST_MODEL = os.getenv("GROQ_FAST_MODEL", "llama-3.1-8b-instant")  # intent classification

# --- Market prices (data.gov.in / Agmarknet) ---
DATA_GOV_API_KEY = os.getenv("DATA_GOV_API_KEY")
MANDI_RESOURCE_ID = "9ef84268-d588-465a-a308-a864a43d0070"  # "Current daily price of various commodities"

# --- RAG ---
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # handles en/hi/te
DOCS_FILE = "data/docs.jsonl"
INDEX_DIR = "index"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 5

# --- Languages ---
SUPPORTED_LANGS = {"en": "English", "hi": "Hindi", "te": "Telugu"}
