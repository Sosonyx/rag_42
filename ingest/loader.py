"""PDF → LlamaIndex nodes → fastembed vectors → Qdrant.

Chaque étape est une fonction pure à responsabilité unique.
L'orchestrateur `ingest()` assemble le pipeline sans contenir de logique métier.
"""
import asyncio
from pathlib import Path
from uuid import uuid4

from fastembed import TextEmbedding
from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import TextNode
from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DOCS_PATH,
    EMBEDDING_DIM,
    EMBEDDING_MODEL,
    QDRANT_COLLECTION,
    QDRANT_URL,
)


def load_documents(path: Path) -> list:
    """Charge tous les PDFs d'un répertoire via LlamaIndex."""
    reader = SimpleDirectoryReader(str(path), required_exts=[".pdf"])
    return reader.load_data()


def split_nodes(documents: list) -> list[TextNode]:
    """Découpe les documents en chunks de taille fixe avec chevauchement."""
    splitter = SentenceSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    return splitter.get_nodes_from_documents(documents)  # type: ignore[return-value]


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Génère les embeddings avec fastembed (modèle local, aucune clé API)."""
    model = TextEmbedding(model_name=EMBEDDING_MODEL)
    return [vec.tolist() for vec in model.embed(texts)]


def build_points(nodes: list[TextNode], vectors: list[list[float]]) -> list[PointStruct]:
    """Associe chaque node à son vecteur pour créer les PointStructs Qdrant."""
    return [
        PointStruct(
            id=str(uuid4()),
            vector=vector,
            payload={
                "text": node.text,
                "source": node.metadata.get("file_name", "unknown"),
            },
        )
        for node, vector in zip(nodes, vectors)
    ]


async def ensure_collection(client: AsyncQdrantClient) -> None:
    """Crée la collection Qdrant si elle n'existe pas encore."""
    exists = await client.collection_exists(QDRANT_COLLECTION)
    if not exists:
        await client.create_collection(
            collection_name=QDRANT_COLLECTION,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )


async def upsert_points(client: AsyncQdrantClient, points: list[PointStruct]) -> None:
    """Insère (ou met à jour) tous les points en un seul batch Qdrant."""
    await client.upsert(collection_name=QDRANT_COLLECTION, points=points)


async def ingest(pdf_dir: Path = DOCS_PATH) -> None:
    """Orchestre le pipeline complet d'ingestion (point d'entrée CLI)."""
    documents = load_documents(pdf_dir)
    nodes = split_nodes(documents)
    texts = [node.text for node in nodes]
    vectors = await asyncio.to_thread(embed_texts, texts)
    points = build_points(nodes, vectors)
    client = AsyncQdrantClient(url=QDRANT_URL, check_compatibility=False)
    await ensure_collection(client)
    await upsert_points(client, points)
    await client.close()
    print(f"✓ {len(points)} chunks ingérés depuis {pdf_dir}")


if __name__ == "__main__":
    asyncio.run(ingest())
