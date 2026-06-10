-- ============================================================
-- Retail Return Authorization System - JSON Duality Views
-- Oracle 23ai JSON Relational Duality
-- ============================================================

-- ============================================================
-- View 1: Customer with nested return requests
-- ============================================================
CREATE OR REPLACE JSON RELATIONAL DUALITY VIEW customer_returns_dv AS
    SELECT JSON {
        'customer_id'     : c.customer_id,
        'name'            : c.name,
        'email'           : c.email,
        'loyalty_tier'    : c.loyalty_tier,
        'total_purchases' : c.total_purchases,
        'return_count'    : c.return_count,
        'risk_score'      : c.risk_score,
        'returns'         : [
            SELECT JSON {
                'return_id'             : rr.return_id,
                'product_id'            : rr.product_id,
                'purchase_date'         : rr.purchase_date,
                'return_requested_date' : rr.return_requested_date,
                'item_condition'        : rr.item_condition,
                'status'                : rr.status,
                'ai_recommendation'     : rr.ai_recommendation,
                'risk_score'            : rr.risk_score,
                'confidence_score'      : rr.confidence_score
            }
            FROM return_requests rr WITH (INSERT, UPDATE, DELETE)
            WHERE rr.customer_id = c.customer_id
        ]
    }
    FROM retail_customers c WITH (INSERT, UPDATE, DELETE);
/

-- ============================================================
-- View 2: Return detail with customer, product, reason nested
-- ============================================================
CREATE OR REPLACE JSON RELATIONAL DUALITY VIEW return_detail_dv AS
    SELECT JSON {
        'return_id'             : rr.return_id,
        'status'                : rr.status,
        'item_condition'        : rr.item_condition,
        'purchase_date'         : rr.purchase_date,
        'return_requested_date' : rr.return_requested_date,
        'ai_recommendation'     : rr.ai_recommendation,
        'risk_score'            : rr.risk_score,
        'confidence_score'      : rr.confidence_score,
        'ai_explanation'        : rr.ai_explanation,
        'customer' : (
            SELECT JSON {
                'customer_id'  : c.customer_id,
                'name'         : c.name,
                'email'        : c.email,
                'loyalty_tier' : c.loyalty_tier,
                'risk_score'   : c.risk_score
            }
            FROM retail_customers c WITH (NOINSERT, NOUPDATE, NODELETE)
            WHERE c.customer_id = rr.customer_id
        ),
        'product' : (
            SELECT JSON {
                'product_id'         : p.product_id,
                'name'               : p.name,
                'category'           : p.category,
                'brand'              : p.brand,
                'price'              : p.price,
                'return_policy_days' : p.return_policy_days
            }
            FROM products p WITH (NOINSERT, NOUPDATE, NODELETE)
            WHERE p.product_id = rr.product_id
        ),
        'reason' : (
            SELECT JSON {
                'reason_code'        : r.reason_code,
                'reason_description' : r.reason_description
            }
            FROM return_reasons r WITH (NOINSERT, NOUPDATE, NODELETE)
            WHERE r.reason_id = rr.reason_id
        )
    }
    FROM return_requests rr WITH (INSERT, UPDATE, DELETE);
/

COMMIT;
