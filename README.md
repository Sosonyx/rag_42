# RAG-42

Pedagogical RAG (Retrieval-Augmented Generation) system for 42 School.
Students ask questions in English; the system finds relevant passages in 42 subject PDFs
and generates a grounded answer via Claude (Anthropic).

## Stack

```
API              FastAPI (async)
Ingestion        LlamaIndex — PDF loading & chunking
Embeddings       fastembed  — BAAI/bge-small-en-v1.5 (local, no API key)
Vector store     Qdrant
LLM              Claude claude-sonnet-4-5 (Anthropic)
Infra            Docker Compose
```

## Setup

```bash
# 1. API key
cp .env.example .env && nano .env   # paste ANTHROPIC_API_KEY

# 2. Start Qdrant + API
make up

# 3. Drop your PDFs in ./docs/ then ingest
make ingest
```

## Usage

```bash
make ask
# (en) Question?> How many users are required in the WordPress database?
```

Or via curl:
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What port must NGINX expose in Inception?"}'
```

> Questions should be in English — the embedding model is English-only.
> Claude will answer in the language of the question regardless.

## Commands

| Command | Description |
|---|---|
| `make up` | Build + start Qdrant & API |
| `make ingest` | Ingest PDFs from ./docs into Qdrant |
| `make ask` | Interactive question prompt |
| `make reset` | Full wipe: clean + rebuild + re-ingest |
| `make logs` | Stream API logs |
| `make down` | Stop containers |
| `make clean` | Stop + delete Qdrant volume |

## Architecture

```
POST /ask
  │
  ├── retrieval/retriever.py
  │     embed_query() ──► query_points() ──► extract_texts()
  │
  └── generation/llm.py
        build_context_block() ──► build_user_message() ──► Claude API
```

## File structure

```
rag-42/
├── ingest/
│   └── loader.py          # PDF → LlamaIndex nodes → embeddings → Qdrant
├── retrieval/
│   └── retriever.py       # query → vector → top-k chunks
├── generation/
│   └── llm.py             # chunks + query → Claude response
├── api/
│   └── main.py            # FastAPI, lifespan, POST /ask
├── scripts/
│   └── display.py         # terminal output formatter
├── config.py              # all constants (model, TOP_K, URLs…)
├── docker-compose.yml     # Qdrant + API
├── Dockerfile
├── requirements.txt
└── docs/                  # ← drop your PDFs here before ingesting
```

## Environment variables

| Variable | Description |
|---|---|
| `ANTHROPIC_API_KEY` | Anthropic API key (required) |

## Architecture decisions

- **English-only queries**: `bge-small-en-v1.5` is an English embedding model. Querying in French degrades retrieval quality on English documents — ask in English for best results.
- **fastembed**: local embeddings, no extra API dependency, native Qdrant compatibility.
- **asyncio.to_thread**: fastembed is synchronous; this runs it in a thread pool without blocking the FastAPI event loop.
- **FastAPI lifespan**: Qdrant client, Anthropic client, and embedding model are initialized once at startup via `app.state` — no global module state.
- **Pure functions**: each step (`build_context_block`, `extract_texts`, etc.) is testable independently without mocking infra.
- **strip_markdown()**: post-processing safety net in `llm.py` that removes residual markdown even when the system prompt is ignored.
