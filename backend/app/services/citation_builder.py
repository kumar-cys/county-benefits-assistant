"""Programmatic citation attachment — NEVER LLM-generated.

This module is the enforcement point for the non-negotiable rule:
every citation comes from policy_chunks DB records / ChromaDB metadata,
never from the LLM's generated text.
"""

import re
from dataclasses import dataclass


@dataclass
class Citation:
    """A citation pulled from chunk metadata."""
    section: str
    clause: str
    page: int
    source_text: str


# Pattern to detect if the LLM's answer text mentions clause/section numbers
# This is used to CATCH hallucinated citations, not to extract them
CLAUSE_MENTION_PATTERN = re.compile(
    r"""(?:
        [Ss]ection\s+(\d+(?:\.\d+)*)      |  # "Section 3.2"
        [Cc]lause\s+(\d+(?:\.\d+)*)        |  # "Clause 3.2.1"
        §\s*(\d+(?:\.\d+)*)                |  # "§ 3.2.1"
        [Pp]age\s+(\d+)                       # "Page 12"
    )""",
    re.VERBOSE,
)


def build_citations(retrieved_metadatas: list[dict], retrieved_documents: list[str]) -> list[Citation]:
    """
    Build citation objects from retrieved chunk metadata.

    This is the ONLY source of citation data. The LLM is never asked
    to produce citations.
    """
    citations: list[Citation] = []
    seen = set()

    for metadata, document in zip(retrieved_metadatas, retrieved_documents):
        # Deduplicate by (section, clause, page)
        key = (metadata["section"], metadata.get("clause", ""), metadata["page"])
        if key in seen:
            continue
        seen.add(key)

        citations.append(Citation(
            section=metadata["section"],
            clause=metadata.get("clause", ""),
            page=metadata["page"],
            source_text=document,
        ))

    return citations


def verify_no_hallucinated_citations(
    llm_answer: str,
    retrieved_metadatas: list[dict],
) -> bool:
    """
    Check if the LLM's answer mentions any section/clause numbers
    that are NOT present in the retrieved chunk metadata.

    Returns True if the answer is SAFE (no hallucinated citations).
    Returns False if the answer references unretrieved citations.
    """
    if not retrieved_metadatas:
        # If no metadata was retrieved, any citation mention is hallucinated
        mentions = CLAUSE_MENTION_PATTERN.findall(llm_answer)
        return len(mentions) == 0

    # Build set of valid references from retrieved metadata
    valid_sections: set[str] = set()
    valid_clauses: set[str] = set()
    valid_pages: set[str] = set()

    for meta in retrieved_metadatas:
        section = meta.get("section", "")
        clause = meta.get("clause", "")
        page = meta.get("page", "")

        # Extract section numbers from strings like "Section 3: Income..."
        sec_match = re.search(r"(\d+(?:\.\d+)*)", section)
        if sec_match:
            valid_sections.add(sec_match.group(1))

        if clause:
            valid_clauses.add(clause)

        if page:
            valid_pages.add(str(page))

    # Find all section/clause/page references in the LLM answer
    for match in CLAUSE_MENTION_PATTERN.finditer(llm_answer):
        section_ref = match.group(1)  # "Section X.Y"
        clause_ref = match.group(2)   # "Clause X.Y.Z"
        symbol_ref = match.group(3)   # "§ X.Y.Z"
        page_ref = match.group(4)     # "Page N"

        if section_ref and section_ref not in valid_sections:
            return False
        if clause_ref and clause_ref not in valid_clauses:
            return False
        if symbol_ref and symbol_ref not in valid_sections and symbol_ref not in valid_clauses:
            return False
        if page_ref and page_ref not in valid_pages:
            return False

    return True


def citations_to_dicts(citations: list[Citation]) -> list[dict]:
    """Convert Citation objects to JSON-serializable dicts for DB storage."""
    return [
        {
            "section": c.section,
            "clause": c.clause,
            "page": c.page,
            "source_text": c.source_text,
        }
        for c in citations
    ]
