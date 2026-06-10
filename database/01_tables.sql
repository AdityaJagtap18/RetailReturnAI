-- ============================================================
-- Retail Return Authorization System - Table Definitions
-- Oracle Database Free 23ai
-- ============================================================

-- Drop existing tables (FK order)
BEGIN EXECUTE IMMEDIATE 'DROP TABLE return_chunks CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE return_requests CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE products CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE return_policies CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE return_reasons CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE retail_customers CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- ============================================================
-- CUSTOMERS
-- ============================================================
CREATE TABLE retail_customers (
    customer_id     NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name            VARCHAR2(100)  NOT NULL,
    email           VARCHAR2(150)  UNIQUE NOT NULL,
    phone           VARCHAR2(20),
    loyalty_tier    VARCHAR2(20)   DEFAULT 'BRONZE'
                    CHECK (loyalty_tier IN ('BRONZE','SILVER','GOLD','PLATINUM')),
    total_purchases NUMBER(10,2)   DEFAULT 0,
    return_count    NUMBER(5)      DEFAULT 0,
    risk_score      NUMBER(4,3)    DEFAULT 0,
    created_at      TIMESTAMP      DEFAULT SYSTIMESTAMP,
    profile_json    CLOB           CHECK (profile_json IS JSON)
);
/

-- ============================================================
-- PRODUCTS
-- ============================================================
CREATE TABLE products (
    product_id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name                VARCHAR2(200) NOT NULL,
    category            VARCHAR2(50)  NOT NULL,
    brand               VARCHAR2(100),
    price               NUMBER(10,2)  NOT NULL,
    return_policy_days  NUMBER(3)     DEFAULT 30,
    is_returnable       NUMBER(1)     DEFAULT 1 CHECK (is_returnable IN (0,1))
);
/

-- ============================================================
-- RETURN_POLICIES
-- ============================================================
CREATE TABLE return_policies (
    policy_id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    policy_name        VARCHAR2(100) NOT NULL,
    category           VARCHAR2(50),
    max_days           NUMBER(3)     DEFAULT 30,
    condition_required VARCHAR2(20)  DEFAULT 'GOOD'
                       CHECK (condition_required IN ('NEW','GOOD','FAIR','ANY')),
    policy_text        CLOB          NOT NULL,
    created_at         TIMESTAMP     DEFAULT SYSTIMESTAMP
);
/

-- ============================================================
-- RETURN_REASONS
-- ============================================================
CREATE TABLE return_reasons (
    reason_id             NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reason_code           VARCHAR2(30)  UNIQUE NOT NULL,
    reason_description    VARCHAR2(200) NOT NULL,
    auto_approve_eligible NUMBER(1)     DEFAULT 0 CHECK (auto_approve_eligible IN (0,1))
);
/

-- ============================================================
-- RETURN_REQUESTS
-- ============================================================
CREATE TABLE return_requests (
    return_id               NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id             NUMBER        NOT NULL,
    product_id              NUMBER        NOT NULL,
    reason_id               NUMBER        NOT NULL,
    purchase_date           DATE          NOT NULL,
    return_requested_date   DATE          DEFAULT SYSDATE,
    item_condition          VARCHAR2(20)  DEFAULT 'GOOD'
                            CHECK (item_condition IN ('NEW','GOOD','FAIR','POOR')),
    status                  VARCHAR2(20)  DEFAULT 'PENDING'
                            CHECK (status IN ('PENDING','APPROVED','DENIED','REQUEST_INFO')),
    ai_recommendation       VARCHAR2(20),
    risk_score              NUMBER(4,3),
    confidence_score        NUMBER(4,3),
    ai_explanation          CLOB,
    next_actions            CLOB,
    created_at              TIMESTAMP     DEFAULT SYSTIMESTAMP,
    CONSTRAINT fk_rr_customer FOREIGN KEY (customer_id) REFERENCES retail_customers(customer_id),
    CONSTRAINT fk_rr_product  FOREIGN KEY (product_id)  REFERENCES products(product_id),
    CONSTRAINT fk_rr_reason   FOREIGN KEY (reason_id)   REFERENCES return_reasons(reason_id)
);
/

-- ============================================================
-- RETURN_CHUNKS  (RAG vector store)
-- embedding VECTOR(384) matches all-MiniLM-L6-v2 output size
-- ============================================================
CREATE TABLE return_chunks (
    chunk_id    NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    return_id   NUMBER        NOT NULL,
    chunk_text  CLOB          NOT NULL,
    embedding   VECTOR(384)   NOT NULL,
    created_at  TIMESTAMP     DEFAULT SYSTIMESTAMP,
    CONSTRAINT fk_rc_return FOREIGN KEY (return_id)
        REFERENCES return_requests(return_id) ON DELETE CASCADE
);
/

COMMIT;
