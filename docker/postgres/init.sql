-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create table for episodic memory (agent task trajectories)
CREATE TABLE IF NOT EXISTS episodic_memories (
    id UUID PRIMARY KEY,
    task_id VARCHAR(255) NOT NULL,
    task_description TEXT NOT NULL,
    trajectory JSONB NOT NULL,
    metadata JSONB,
    embedding VECTOR(768), -- Gemini text-embedding-004 uses 768 dimensions by default
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Create HNSW index for fast vector similarity search
CREATE INDEX IF NOT EXISTS episodic_memories_embedding_idx 
ON episodic_memories USING hnsw (embedding vector_cosine_ops);
