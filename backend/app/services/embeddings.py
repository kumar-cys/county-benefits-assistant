"""OpenAI text-embedding-3-small wrapper.

Single embedding model used consistently for both ingestion and query-time.
"""

from langchain_huggingface import HuggingFaceEmbeddings
from app.config import get_settings

settings = get_settings()

# Singleton instance — same model for ingestion AND query-time
_embeddings_model: HuggingFaceEmbeddings | None = None

def get_embeddings_model() -> HuggingFaceEmbeddings:
    """Return the singleton HuggingFace embeddings model."""
    global _embeddings_model
    if _embeddings_model is None:
        _embeddings_model = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )
    return _embeddings_model


async def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of texts using the approved embedding model."""
    model = get_embeddings_model()
    return await model.aembed_documents(texts)


async def embed_query(text: str) -> list[float]:
    """Embed a single query using the approved embedding model."""
    model = get_embeddings_model()
    return await model.aembed_query(text)
