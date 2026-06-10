import array
import logging
from sentence_transformers import SentenceTransformer
from backend.app.config import EMBEDDING_MODEL, TOP_K_CHUNKS, CHUNK_SIZE, CHUNK_OVERLAP
from backend.app.models import VectorSearchResult

logger = logging.getLogger(__name__)

_model: SentenceTransformer | None = None


def load_model() -> SentenceTransformer:
    """Singleton — load embedding model once, reuse across calls."""
    global _model
    if _model is None:
        logger.info("Loading embedding model: %s", EMBEDDING_MODEL)
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model


def generate_embedding(text: str) -> array.array:
    """
    Generate VECTOR(384) embedding from text.
    Uses array.array('f', ...) — same pattern as Loan project.
    """
    model = load_model()
    return array.array("f", model.encode(text).tolist())


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks for RAG."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return [c for c in chunks if c.strip()]


def store_chunks(return_id: int, text: str, conn) -> int:
    """
    Chunk text, generate embeddings, store in return_chunks table.
    Returns number of chunks stored.
    """
    chunks = chunk_text(text)
    cur = conn.cursor()
    count = 0
    try:
        for chunk in chunks:
            embedding = generate_embedding(chunk)
            cur.execute(
                """
                INSERT INTO return_chunks (return_id, chunk_text, embedding)
                VALUES (:1, :2, :3)
                """,
                (return_id, chunk, embedding)
            )
            count += 1
        conn.commit()
        logger.info("Stored %d chunks for return_id=%d", count, return_id)
    except Exception as e:
        conn.rollback()
        logger.error("store_chunks error: %s", e)
        raise
    finally:
        cur.close()
    return count


def search_similar(query: str, top_k: int = TOP_K_CHUNKS, conn=None) -> list[VectorSearchResult]:
    """
    Oracle Vector Search — VECTOR_DISTANCE with COSINE.
    Same pattern as Loan project policy_vectors search.
    """
    query_embedding = generate_embedding(query)
    cur = conn.cursor()
    results = []
    try:
        cur.execute(
            """
            SELECT
                chunk_id,
                return_id,
                chunk_text,
                VECTOR_DISTANCE(embedding, :1, COSINE) AS distance
            FROM return_chunks
            ORDER BY distance
            FETCH FIRST :2 ROWS ONLY
            """,
            [query_embedding, top_k]
        )
        for row in cur:
            chunk_text_val = row[2]
            if hasattr(chunk_text_val, "read"):
                chunk_text_val = chunk_text_val.read()
            results.append(VectorSearchResult(
                chunk_id=row[0],
                return_id=row[1],
                chunk_text=chunk_text_val,
                distance=float(row[3])
            ))
    finally:
        cur.close()
    return results
