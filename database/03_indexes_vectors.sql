-- ============================================================
-- Retail Return Authorization System - Indexes & Vector Index
-- ============================================================

-- Standard indexes
CREATE INDEX idx_rr_customer   ON return_requests(customer_id);
CREATE INDEX idx_rr_product    ON return_requests(product_id);
CREATE INDEX idx_rr_status     ON return_requests(status);
CREATE INDEX idx_rr_created    ON return_requests(created_at);
CREATE INDEX idx_rc_return     ON return_chunks(return_id);
CREATE INDEX idx_prod_category ON products(category);
CREATE INDEX idx_pol_category  ON return_policies(category);

-- HNSW Vector index on return_chunks.embedding
-- Enables fast Oracle Vector Search (same as Oracle RAG workshop pattern)
CREATE VECTOR INDEX idx_return_chunks_emb
    ON return_chunks(embedding)
    ORGANIZATION INMEMORY NEIGHBOR GRAPH
    DISTANCE COSINE
    WITH TARGET ACCURACY 95;

COMMIT;
