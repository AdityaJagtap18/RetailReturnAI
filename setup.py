"""
Setup script — runs all SQL files in order, then loads policy embeddings.
Usage: python setup.py
"""
import os
import sys
import array
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Load .env
from dotenv import load_dotenv
load_dotenv()

import oracledb
from sentence_transformers import SentenceTransformer

ORACLE_USER     = os.getenv("ORACLE_USER", "oracle_poc")
ORACLE_PASSWORD = os.getenv("ORACLE_PASSWORD", "Oracle123")
ORACLE_DSN      = os.getenv("ORACLE_DSN", "localhost/FREEPDB1")

SQL_DIR = os.path.join(os.path.dirname(__file__), "database")
SQL_FILES = [
    "01_tables.sql",
    "02_sample_data.sql",
    "03_indexes_vectors.sql",
    "04_duality_views.sql",
]


def connect():
    return oracledb.connect(
        user=ORACLE_USER,
        password=ORACLE_PASSWORD,
        dsn=ORACLE_DSN
    )


def run_sql_file(conn, filepath):
    """Execute each SQL statement in a file, split by '/' or ';'."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Split on '/' (PL/SQL blocks) or ';' (regular SQL)
    statements = []
    current = []
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == "/":
            stmt = "\n".join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []
        elif stripped.endswith(";"):
            current.append(stripped[:-1])
            stmt = "\n".join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []
        else:
            current.append(line)

    cur = conn.cursor()
    success = 0
    for stmt in statements:
        if not stmt.strip():
            continue
        try:
            cur.execute(stmt)
            conn.commit()
            success += 1
        except oracledb.DatabaseError as e:
            logger.warning("SQL warning (non-fatal): %s", e)
    cur.close()
    logger.info("  %d statements executed from %s", success, os.path.basename(filepath))


def load_policy_embeddings(conn):
    """
    Load return_policies text into return_chunks with embeddings.
    Same pattern as Loan project load_embeddings.py.
    """
    logger.info("Loading policy embeddings into return_chunks...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    cur = conn.cursor()
    cur.execute("SELECT policy_id, policy_text FROM return_policies")
    rows = cur.fetchall()
    cur.close()

    logger.info("Found %d policies to embed", len(rows))

    # Need a placeholder return_id=0 for policy chunks — insert a dummy if needed
    # We store policy chunks under return_id=1 (first return) as general context
    cur = conn.cursor()
    count = 0
    for policy_id, policy_text in rows:
        if hasattr(policy_text, "read"):
            policy_text = policy_text.read()
        policy_text = str(policy_text)

        embedding = array.array("f", model.encode(policy_text).tolist())

        # Try to store under return_id=1 (sample data must exist)
        try:
            cur.execute(
                """
                INSERT INTO return_chunks (return_id, chunk_text, embedding)
                VALUES (:1, :2, :3)
                """,
                (1, f"[Policy {policy_id}] {policy_text[:500]}", embedding)
            )
            count += 1
        except Exception as e:
            logger.warning("Could not store policy %d embedding: %s", policy_id, e)

    conn.commit()
    cur.close()
    logger.info("Stored %d policy embeddings", count)


def main():
    logger.info("Connecting to Oracle: %s@%s", ORACLE_USER, ORACLE_DSN)
    try:
        conn = connect()
        logger.info("Connected successfully")
    except Exception as e:
        logger.error("Connection failed: %s", e)
        sys.exit(1)

    # Run SQL files in order
    for sql_file in SQL_FILES:
        filepath = os.path.join(SQL_DIR, sql_file)
        if not os.path.exists(filepath):
            logger.warning("File not found: %s", filepath)
            continue
        logger.info("Running %s...", sql_file)
        try:
            run_sql_file(conn, filepath)
        except Exception as e:
            logger.error("Failed on %s: %s", sql_file, e)
            conn.close()
            sys.exit(1)

    # Load embeddings
    try:
        load_policy_embeddings(conn)
    except Exception as e:
        logger.warning("Embedding load failed (non-fatal): %s", e)

    conn.close()
    logger.info("Setup complete! Start the API: uvicorn backend.app.main:app --reload")
    logger.info("Start the UI:  streamlit run frontend/streamlit_app.py")


if __name__ == "__main__":
    main()
