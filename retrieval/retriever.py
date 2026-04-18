"""Query → embedding → recherche Qdrant → top-k chunks texte.

Aucun état global : le modèle d'embedding et le client sont injectés.
Cela facilite les tests unitaires (on peut mocker chaque dépendance séparément).
"""
import asyncio

from fastembed import TextEmbedding
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import ScoredPoint

from config import QDRANT_COLLECTION, TOP_K


def embed_query(model: TextEmbedding, query: str) -> list[float]:
    """Transforme une requête en vecteur (synchrone — fastembed n'est pas async)."""
    return next(model.embed([query])).tolist()


async def search_collection(
    client: AsyncQdrantClient,
    vector: list[float],
) -> list[ScoredPoint]:
    """Interroge Qdrant pour les TOP_K voisins les plus proches (API >= 1.10)."""
    response = await client.query_points(
        collection_name=QDRANT_COLLECTION,
        query=vector,
        limit=TOP_K,
    )
    return response.points


def extract_texts(results: list[ScoredPoint]) -> list[str]:
    """Extrait les textes des payloads Qdrant (filtre les payloads vides)."""
    return [hit.payload["text"] for hit in results if hit.payload and "text" in hit.payload]


async def retrieve(
    client: AsyncQdrantClient,
    model: TextEmbedding,
    query: str,
) -> list[str]:
    """Pipeline complet : chaîne de texte → top-k chunks pertinents."""
    # asyncio.to_thread évite de bloquer la boucle d'événements FastAPI
    vector = await asyncio.to_thread(embed_query, model, query)
    results = await search_collection(client, vector)
    return extract_texts(results)
