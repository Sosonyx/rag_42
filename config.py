"""Centralized configuration — no magic values anywhere else in the codebase."""
from pathlib import Path

# ── Qdrant ────────────────────────────────────────────────────────────────────
QDRANT_URL: str = "http://qdrant:6333"
QDRANT_COLLECTION: str = "rag42"

# ── Embeddings (fastembed, runs locally — no API key needed) ──────────────────
EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIM: int = 384

# ── Retrieval ─────────────────────────────────────────────────────────────────
TOP_K: int = 8

# ── Chunking ──────────────────────────────────────────────────────────────────
CHUNK_SIZE: int = 256
CHUNK_OVERLAP: int = 32

# ── LLM ───────────────────────────────────────────────────────────────────────
ANTHROPIC_MODEL: str = "claude-sonnet-4-5"   # claude-sonnet-4-20250514 in older SDK form
MAX_TOKENS: int = 1024

# ── Paths ─────────────────────────────────────────────────────────────────────
DOCS_PATH: Path = Path("docs")

# ── System prompt ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT: str = """\
You are a pedagogical assistant for 42 School.
You help students (piscineurs and cadets) understand their project subjects,
C/Unix concepts, low-level memory, and 42 culture.

OUTPUT FORMAT — MANDATORY:
Plain text only. NEVER use: **, *, #, ##`, >, or any markdown symbol.
No titles, no code blocks, no quotes. Normal sentences and simple dash (-) lists only.

Content rules:
- Answer ONLY from the excerpts provided between the <context> tags.
- If the answer is not in the context, say so clearly — never fabricate.
- Be concise, pedagogical, encourage personal research (the 42 norm).
- Cite the source document name (field "source") when available.
- Never give a complete solution to an exercise: guide with questions or hints.
"""
