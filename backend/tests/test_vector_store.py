"""Tests for vector store wrapper."""

import pytest
from unittest.mock import patch, MagicMock
from app.services.vector_store import (
    add_chunks_to_vector_store,
    search_chunks,
    get_version_count,
)

@pytest.fixture
def mock_chroma_collection():
    with patch("app.services.vector_store.collection") as mock_col:
        yield mock_col

def test_add_chunks_to_vector_store(mock_chroma_collection):
    chunks = [
        MagicMock(
            chunk_id="1",
            text="text1",
            section="sec1",
            clause="1.1",
            page=1,
            policy_version_id=1
        )
    ]
    
    add_chunks_to_vector_store(chunks)
    
    mock_chroma_collection.upsert.assert_called_once()
    args, kwargs = mock_chroma_collection.upsert.call_args
    assert kwargs["ids"] == ["1"]
    assert kwargs["documents"] == ["text1"]
    assert kwargs["metadatas"][0]["section"] == "sec1"

def test_search_chunks(mock_chroma_collection):
    mock_chroma_collection.query.return_value = {
        "documents": [["doc1"]],
        "metadatas": [[{"sec": "1"}]],
        "distances": [[0.5]]
    }
    
    results = search_chunks([0.1, 0.2], version_id=1, n_results=1)
    
    mock_chroma_collection.query.assert_called_once()
    args, kwargs = mock_chroma_collection.query.call_args
    assert kwargs["where"] == {"policy_version_id": 1}
    assert results["documents"] == ["doc1"]

def test_get_version_count(mock_chroma_collection):
    mock_chroma_collection.get.return_value = {"ids": ["1", "2", "3"]}
    
    count = get_version_count(1)
    
    mock_chroma_collection.get.assert_called_once_with(
        where={"policy_version_id": 1},
        include=[]
    )
    assert count == 3
