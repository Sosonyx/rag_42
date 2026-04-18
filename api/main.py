"""FastAPI — point d'entrée HTTP. Une seule route : POST /ask.

Le `lifespan` est le mécanisme FastAPI pour initialiser/libérer des ressources
partagées sans état global (équivalent du constructeur/destructeur en C++).
"""
from contextlib import asynccontextmanager
from typing import AsyncIterator

from anthropic import AsyncAnthropic
from fastapi import FastAPI, HTTPException
from qdrant_client.http.exceptions import UnexpectedResponse
from fastembed import TextEmbedding
from pydantic import BaseModel, Field
from qdrant_client import AsyncQdrantClient

from config import EMBEDDING_MODEL, QDRANT_URL
from generation.llm import generate
from retrieval.retriever import retrieve


# ── Schémas Pydantic (validation automatique des entrées/sorties) ─────────────

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000, description="Question en langage naturel")


class AskResponse(BaseModel):
    answer: str
    chunks_used: int


# ── Lifespan : initialisation unique des ressources partagées ─────────────────

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Démarre les clients une seule fois au lancement ; les libère à l'arrêt."""
    app.state.qdrant = AsyncQdrantClient(url=QDRANT_URL, check_compatibility=False)
    app.state.anthropic = AsyncAnthropic()
    app.state.embedder = TextEmbedding(model_name=EMBEDDING_MODEL)
    yield
    await app.state.qdrant.close()


# ── Application ───────────────────────────────────────────────────────────────

app = FastAPI(title="RAG-42", version="1.0.0", lifespan=lifespan)


@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    """Récupère les chunks pertinents puis génère une réponse avec Claude."""
    try:
        chunks = await retrieve(
            client=app.state.qdrant,
            model=app.state.embedder,
            query=request.question,
        )
    except UnexpectedResponse as e:
        if e.status_code == 404:
            raise HTTPException(status_code=503, detail="BASE_VIDE")
        raise
    if not chunks:
        raise HTTPException(status_code=404, detail="Aucun contenu pertinent trouvé.")
    answer = await generate(
        client=app.state.anthropic,
        chunks=chunks,
        query=request.question,
    )
    return AskResponse(answer=answer, chunks_used=len(chunks))
