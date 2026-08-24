"""ChromaDB operations — persistent vector store for policy chunks.

Each vector stores metadata: policy_version_id, section, clause, page, chunk_db_id
so that citations can be programmatically attached without LLM involvement.
"""

import logging

import chromadb
from chromadb.config import Settings as ChromaSettings
from app.config import get_settings
from app.services.chunker import PolicyChunkData

settings = get_settings()
logger = logging.getLogger(__name__)

# Singleton ChromaDB client
_chroma_client: chromadb.ClientAPI | None = None


def get_chroma_client() -> chromadb.ClientAPI:
    """Return the persistent ChromaDB client."""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_collection():
    """Get or create the policy_chunks collection."""
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},  # Cosine similarity
    )


def add_chunks_to_vectordb(
    chunks: list[PolicyChunkData],
    embeddings: list[list[float]],
) -> int:
    """
    Batch-upsert chunks into ChromaDB with full metadata.

    Returns the number of chunks added.
    """
    collection = get_collection()

    ids = [chunk.chunk_id for chunk in chunks]
    documents = [chunk.text for chunk in chunks]
    metadatas = [
        {
            "policy_version_id": chunk.policy_version_id,
            "section": chunk.section,
            "clause": chunk.clause or "",
            "page": chunk.page,
        }
        for chunk in chunks
    ]

    # Upsert in batches of 100 (ChromaDB batch limit)
    batch_size = 100
    total_added = 0

    for i in range(0, len(ids), batch_size):
        batch_end = min(i + batch_size, len(ids))
        collection.upsert(
            ids=ids[i:batch_end],
            documents=documents[i:batch_end],
            embeddings=embeddings[i:batch_end],
            metadatas=metadatas[i:batch_end],
        )
        total_added += batch_end - i

    return total_added


def search_chunks(
    query_embedding: list[float],
    policy_version_id: int,
    k: int = 5,
) -> dict:
    """
    Retrieve top-k chunks from the active policy version.

    Returns dict with keys: ids, documents, metadatas, distances
    Distances are cosine distances (lower = more similar).
    """
    collection = get_collection()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        where={"policy_version_id": policy_version_id},
        include=["documents", "metadatas", "distances"],
    )

    return {
        "ids": results["ids"][0] if results["ids"] else [],
        "documents": results["documents"][0] if results["documents"] else [],
        "metadatas": results["metadatas"][0] if results["metadatas"] else [],
        "distances": results["distances"][0] if results["distances"] else [],
    }


def delete_by_version(policy_version_id: int) -> None:
    """Delete all chunks for a given policy version from ChromaDB."""
    try:
        collection = get_collection()
        results = collection.get(
            where={"policy_version_id": policy_version_id},
            include=[],
        )
        if results["ids"]:
            collection.delete(ids=results["ids"])
            logger.info("Deleted %d chunks for version %d", len(results["ids"]), policy_version_id)
    except Exception as e:
        logger.error("Failed to delete chunks for version %d: %s", policy_version_id, e)
        raise


def get_collection_count() -> int:
    """Return total number of vectors in the collection."""
    try:
        collection = get_collection()
        return collection.count()
    except Exception as e:
        logger.warning("Failed to get collection count: %s", e)
        return 0


def get_version_count(policy_version_id: int) -> int:
    """Return number of vectors for a specific policy version."""
    try:
        collection = get_collection()
        results = collection.get(
            where={"policy_version_id": policy_version_id},
            include=[],
        )
        return len(results["ids"]) if results["ids"] else 0
    except Exception as e:
        logger.warning("Failed to get version count for %d: %s", policy_version_id, e)
        return 0
