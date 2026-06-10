import logging
from backend.app.db import fetch_one, fetch_all, execute_query, read_clob
from backend.app.models import (
    Customer, Product, ReturnPolicy, ReturnReason,
    ReturnRequest, ReturnRequestCreate
)

logger = logging.getLogger(__name__)


def get_customer(customer_id: int, conn) -> Customer:
    row = fetch_one(conn,
        "SELECT * FROM retail_customers WHERE customer_id = :1", [customer_id])
    if not row:
        raise ValueError(f"Customer {customer_id} not found")
    return Customer(**row)


def get_product(product_id: int, conn) -> Product:
    row = fetch_one(conn,
        "SELECT * FROM products WHERE product_id = :1", [product_id])
    if not row:
        raise ValueError(f"Product {product_id} not found")
    return Product(**row)


def get_reason(reason_id: int, conn) -> ReturnReason:
    row = fetch_one(conn,
        "SELECT * FROM return_reasons WHERE reason_id = :1", [reason_id])
    if not row:
        raise ValueError(f"Reason {reason_id} not found")
    return ReturnReason(**row)


def get_return_request(return_id: int, conn) -> ReturnRequest:
    row = fetch_one(conn,
        "SELECT * FROM return_requests WHERE return_id = :1", [return_id])
    if not row:
        raise ValueError(f"Return request {return_id} not found")
    row["ai_explanation"] = read_clob(row.get("ai_explanation"))
    row["next_actions"]   = read_clob(row.get("next_actions"))
    return ReturnRequest(**row)


def get_customer_history(customer_id: int, conn) -> list[ReturnRequest]:
    rows = fetch_all(conn,
        """
        SELECT * FROM return_requests
        WHERE customer_id = :1
        ORDER BY created_at DESC
        """, [customer_id])
    result = []
    for row in rows:
        row["ai_explanation"] = read_clob(row.get("ai_explanation"))
        row["next_actions"]   = read_clob(row.get("next_actions"))
        result.append(ReturnRequest(**row))
    return result


def create_return_request(data: ReturnRequestCreate, conn) -> ReturnRequest:
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO return_requests
                (customer_id, product_id, reason_id, purchase_date, item_condition)
            VALUES (:1, :2, :3, :4, :5)
            """,
            (data.customer_id, data.product_id, data.reason_id,
             data.purchase_date, data.item_condition)
        )
        conn.commit()

        # Get the newly created return_id
        row = fetch_one(conn,
            """
            SELECT * FROM return_requests
            WHERE customer_id = :1
            ORDER BY created_at DESC
            FETCH FIRST 1 ROW ONLY
            """, [data.customer_id])
        row["ai_explanation"] = read_clob(row.get("ai_explanation"))
        row["next_actions"]   = read_clob(row.get("next_actions"))
        return ReturnRequest(**row)
    except Exception as e:
        conn.rollback()
        logger.error("create_return_request error: %s", e)
        raise
    finally:
        cur.close()


def update_return_status(return_id: int, status: str, conn):
    execute_query(conn,
        "UPDATE return_requests SET status = :1 WHERE return_id = :2",
        [status, return_id])


def get_policy_rules(category: str, conn) -> list[ReturnPolicy]:
    rows = fetch_all(conn,
        """
        SELECT * FROM return_policies
        WHERE category = :1 OR category IS NULL
        ORDER BY category NULLS LAST
        """, [category])
    result = []
    for row in rows:
        row["policy_text"] = read_clob(row.get("policy_text"))
        result.append(ReturnPolicy(**row))
    return result


def get_all_returns(conn) -> list[dict]:
    return fetch_all(conn,
        """
        SELECT rr.return_id, rr.customer_id, c.name AS customer_name,
               p.name AS product_name, p.category,
               rr.status, rr.risk_score, rr.confidence_score,
               rr.item_condition, rr.return_requested_date, rr.created_at
        FROM return_requests rr
        JOIN retail_customers c ON c.customer_id = rr.customer_id
        JOIN products  p ON p.product_id  = rr.product_id
        ORDER BY rr.created_at DESC
        """)


def get_stats(conn) -> dict:
    row = fetch_one(conn,
        """
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN status='APPROVED'     THEN 1 ELSE 0 END) AS approved,
            SUM(CASE WHEN status='DENIED'       THEN 1 ELSE 0 END) AS denied,
            SUM(CASE WHEN status='PENDING'      THEN 1 ELSE 0 END) AS pending,
            SUM(CASE WHEN status='REQUEST_INFO' THEN 1 ELSE 0 END) AS request_info,
            ROUND(AVG(risk_score), 3) AS avg_risk
        FROM return_requests
        """)
    return row
