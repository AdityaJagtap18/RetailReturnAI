import logging
import oracledb
from backend.app.config import ORACLE_USER, ORACLE_PASSWORD, ORACLE_DSN

logger = logging.getLogger(__name__)


def get_connection():
    """Return a new Oracle DB connection. Same pattern as Loan project."""
    return oracledb.connect(
        user=ORACLE_USER,
        password=ORACLE_PASSWORD,
        dsn=ORACLE_DSN
    )


def read_clob(value):
    """Convert Oracle CLOB to string — same pattern as Loan project."""
    if value is None:
        return None
    if hasattr(value, "read"):
        return value.read()
    return str(value)


def execute_query(conn, sql, params=None):
    """Execute a DML statement (INSERT / UPDATE / DELETE)."""
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error("execute_query error: %s", e)
        raise
    finally:
        cur.close()


def fetch_one(conn, sql, params=None):
    """Fetch a single row as a dict."""
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
        columns = [col[0].lower() for col in cur.description]
        row = cur.fetchone()
        if row is None:
            return None
        return dict(zip(columns, row))
    finally:
        cur.close()


def fetch_all(conn, sql, params=None):
    """Fetch all rows as a list of dicts."""
    cur = conn.cursor()
    try:
        cur.execute(sql, params or [])
        columns = [col[0].lower() for col in cur.description]
        return [dict(zip(columns, row)) for row in cur.fetchall()]
    finally:
        cur.close()
