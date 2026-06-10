import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY   = os.getenv("OPENAI_API_KEY", "")
ORACLE_USER      = os.getenv("ORACLE_USER", "oracle_poc")
ORACLE_PASSWORD  = os.getenv("ORACLE_PASSWORD", "Oracle123")
ORACLE_DSN       = os.getenv("ORACLE_DSN", "localhost/FREEPDB1")
EMBEDDING_MODEL  = "all-MiniLM-L6-v2"
OPENAI_MODEL     = "gpt-3.5-turbo"
TOP_K_CHUNKS     = 3
CHUNK_SIZE       = 500
CHUNK_OVERLAP    = 50
