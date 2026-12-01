-- HNSW index for approx. cosine similarity search

CREATE INDEX idx_perfume_embedding_hnsw
ON perfume
USING hnsw (embedding vector_cosine_ops)
WITH (
    m = 16,
    ef_construction = 64
);
