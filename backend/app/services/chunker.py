"""Clause-based chunking with metadata preservation.

Chunks by clause boundary. If a clause exceeds MAX_CHUNK_TOKENS,
sub-chunks with overlap while preserving parent section/clause/page
metadata on every sub-chunk.
"""

import uuid
from dataclasses import dataclass
from app.services.pdf_parser import ExtractedBlock


MAX_CHUNK_TOKENS = 1500  # Approximate token limit before sub-chunking
OVERLAP_TOKENS = 200     # Overlap for sub-chunks
CHARS_PER_TOKEN = 4      # Rough approximation


@dataclass
class PolicyChunkData:
    """A chunk ready for embedding and storage."""
    chunk_id: str         # Deterministic UUID for ChromaDB
    section: str
    clause: str
    page: int
    text: str
    policy_version_id: int


def _estimate_tokens(text: str) -> int:
    """Rough token estimate (4 chars ≈ 1 token)."""
    return len(text) // CHARS_PER_TOKEN


def _generate_chunk_id(policy_version_id: int, section: str, clause: str, page: int, sub_index: int = 0) -> str:
    """Generate a deterministic UUID5 for deduplication."""
    namespace = uuid.UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890")
    key = f"{policy_version_id}:{section}:{clause}:{page}:{sub_index}"
    return str(uuid.uuid5(namespace, key))


def _sub_chunk_text(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    """Split text into overlapping sub-chunks by character boundary (at word breaks)."""
    if len(text) <= max_chars:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + max_chars

        # Find a word boundary to avoid cutting mid-word
        if end < len(text):
            space_pos = text.rfind(" ", start, end)
            if space_pos > start:
                end = space_pos

        chunks.append(text[start:end].strip())
        start = end - overlap_chars
        if start < 0:
            start = 0

    return [c for c in chunks if c]


def chunk_blocks(
    blocks: list[ExtractedBlock],
    policy_version_id: int,
) -> list[PolicyChunkData]:
    """
    Group extracted blocks by clause and produce chunks.

    Strategy:
    1. Group consecutive blocks sharing the same (section, clause)
    2. Each group = one chunk (a clause is a semantically complete policy unit)
    3. If a group's text exceeds MAX_CHUNK_TOKENS, sub-chunk with overlap
    4. Every chunk/sub-chunk carries the full section/clause/page metadata
    """
    if not blocks:
        return []

    # Group blocks by (section, clause) runs
    groups: list[dict] = []
    current_group = {
        "section": blocks[0].section,
        "clause": blocks[0].clause,
        "page": blocks[0].page,
        "texts": [blocks[0].text],
    }

    for block in blocks[1:]:
        same_section = block.section == current_group["section"]
        same_clause = block.clause == current_group["clause"]

        if same_section and same_clause:
            current_group["texts"].append(block.text)
        else:
            groups.append(current_group)
            current_group = {
                "section": block.section,
                "clause": block.clause,
                "page": block.page,
                "texts": [block.text],
            }

    groups.append(current_group)

    # Convert groups to chunks, sub-chunking if needed
    chunks: list[PolicyChunkData] = []

    for group in groups:
        full_text = "\n\n".join(group["texts"]).strip()
        if not full_text:
            continue

        token_count = _estimate_tokens(full_text)

        if token_count <= MAX_CHUNK_TOKENS:
            chunk_id = _generate_chunk_id(
                policy_version_id, group["section"], group["clause"], group["page"]
            )
            chunks.append(PolicyChunkData(
                chunk_id=chunk_id,
                section=group["section"],
                clause=group["clause"],
                page=group["page"],
                text=full_text,
                policy_version_id=policy_version_id,
            ))
        else:
            # Sub-chunk with overlap, preserving metadata
            max_chars = MAX_CHUNK_TOKENS * CHARS_PER_TOKEN
            overlap_chars = OVERLAP_TOKENS * CHARS_PER_TOKEN
            sub_texts = _sub_chunk_text(full_text, max_chars, overlap_chars)

            for sub_idx, sub_text in enumerate(sub_texts):
                chunk_id = _generate_chunk_id(
                    policy_version_id, group["section"], group["clause"],
                    group["page"], sub_index=sub_idx,
                )
                chunks.append(PolicyChunkData(
                    chunk_id=chunk_id,
                    section=group["section"],
                    clause=group["clause"] or f"(part {sub_idx + 1})",
                    page=group["page"],
                    text=sub_text,
                    policy_version_id=policy_version_id,
                ))

    return chunks
