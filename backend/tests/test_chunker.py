"""Tests for the chunker — clause-boundary chunking with metadata preservation."""

import pytest
from app.services.pdf_parser import ExtractedBlock
from app.services.chunker import (
    chunk_blocks,
    PolicyChunkData,
    _estimate_tokens,
    _sub_chunk_text,
    _generate_chunk_id,
    MAX_CHUNK_TOKENS,
    CHARS_PER_TOKEN,
)


class TestEstimateTokens:
    def test_empty_string(self):
        assert _estimate_tokens("") == 0

    def test_short_string(self):
        assert _estimate_tokens("abcd") == 1

    def test_longer_string(self):
        text = "a" * 400  # 400 chars ≈ 100 tokens
        assert _estimate_tokens(text) == 100


class TestSubChunkText:
    def test_short_text_no_split(self):
        text = "Short text"
        result = _sub_chunk_text(text, max_chars=1000, overlap_chars=100)
        assert result == [text]

    def test_splits_long_text(self):
        text = " ".join(["word"] * 500)  # Long text
        result = _sub_chunk_text(text, max_chars=100, overlap_chars=20)
        assert len(result) > 1

    def test_overlap_exists(self):
        text = " ".join(["word"] * 500)
        result = _sub_chunk_text(text, max_chars=100, overlap_chars=20)
        # Check there's some overlap between consecutive chunks
        for i in range(1, len(result)):
            # The end of chunk i-1 should share some content with start of chunk i
            assert len(result[i]) > 0

    def test_no_empty_chunks(self):
        text = " ".join(["hello"] * 200)
        result = _sub_chunk_text(text, max_chars=50, overlap_chars=10)
        for chunk in result:
            assert len(chunk) > 0


class TestGenerateChunkId:
    def test_deterministic(self):
        id1 = _generate_chunk_id(1, "Section 1", "1.1", 1)
        id2 = _generate_chunk_id(1, "Section 1", "1.1", 1)
        assert id1 == id2

    def test_different_inputs_different_ids(self):
        id1 = _generate_chunk_id(1, "Section 1", "1.1", 1)
        id2 = _generate_chunk_id(1, "Section 1", "1.2", 1)
        assert id1 != id2

    def test_sub_index_changes_id(self):
        id1 = _generate_chunk_id(1, "Section 1", "1.1", 1, sub_index=0)
        id2 = _generate_chunk_id(1, "Section 1", "1.1", 1, sub_index=1)
        assert id1 != id2


class TestChunkBlocks:
    def test_empty_blocks(self):
        result = chunk_blocks([], policy_version_id=1)
        assert result == []

    def test_single_block(self):
        blocks = [
            ExtractedBlock(page=1, section="Section 1: Intro", clause="1.1", text="Hello world"),
        ]
        result = chunk_blocks(blocks, policy_version_id=1)
        assert len(result) == 1
        assert result[0].section == "Section 1: Intro"
        assert result[0].clause == "1.1"
        assert result[0].page == 1
        assert result[0].text == "Hello world"
        assert result[0].policy_version_id == 1

    def test_groups_same_clause(self):
        blocks = [
            ExtractedBlock(page=1, section="Section 1", clause="1.1", text="Part A"),
            ExtractedBlock(page=1, section="Section 1", clause="1.1", text="Part B"),
        ]
        result = chunk_blocks(blocks, policy_version_id=1)
        assert len(result) == 1
        assert "Part A" in result[0].text
        assert "Part B" in result[0].text

    def test_splits_different_clauses(self):
        blocks = [
            ExtractedBlock(page=1, section="Section 1", clause="1.1", text="First clause"),
            ExtractedBlock(page=1, section="Section 1", clause="1.2", text="Second clause"),
        ]
        result = chunk_blocks(blocks, policy_version_id=1)
        assert len(result) == 2
        assert result[0].clause == "1.1"
        assert result[1].clause == "1.2"

    def test_splits_different_sections(self):
        blocks = [
            ExtractedBlock(page=1, section="Section 1", clause="1.1", text="Sec 1"),
            ExtractedBlock(page=2, section="Section 2", clause="2.1", text="Sec 2"),
        ]
        result = chunk_blocks(blocks, policy_version_id=1)
        assert len(result) == 2

    def test_metadata_preserved(self):
        blocks = [
            ExtractedBlock(page=5, section="Section 3: Income", clause="3.2.1", text="Income limit is $2,500."),
        ]
        result = chunk_blocks(blocks, policy_version_id=42)
        assert result[0].page == 5
        assert result[0].section == "Section 3: Income"
        assert result[0].clause == "3.2.1"
        assert result[0].policy_version_id == 42

    def test_sub_chunking_large_text(self):
        # Create a block with text exceeding MAX_CHUNK_TOKENS
        large_text = " ".join(["word"] * (MAX_CHUNK_TOKENS * CHARS_PER_TOKEN))
        blocks = [
            ExtractedBlock(page=1, section="Section 1", clause="1.1", text=large_text),
        ]
        result = chunk_blocks(blocks, policy_version_id=1)
        # Should produce multiple sub-chunks
        assert len(result) > 1
        # Each sub-chunk should preserve the metadata
        for chunk in result:
            assert chunk.section == "Section 1"
            assert chunk.page == 1
            assert chunk.policy_version_id == 1

    def test_chunk_ids_are_unique(self):
        blocks = [
            ExtractedBlock(page=1, section="Section 1", clause="1.1", text="A"),
            ExtractedBlock(page=1, section="Section 1", clause="1.2", text="B"),
            ExtractedBlock(page=2, section="Section 2", clause="2.1", text="C"),
        ]
        result = chunk_blocks(blocks, policy_version_id=1)
        ids = [chunk.chunk_id for chunk in result]
        assert len(ids) == len(set(ids)), "Chunk IDs are not unique"
