"""Tests for the citation builder — citation construction and hallucination detection."""

import pytest
from app.services.citation_builder import (
    build_citations,
    verify_no_hallucinated_citations,
    citations_to_dicts,
    Citation,
    CLAUSE_MENTION_PATTERN,
)


class TestBuildCitations:
    def test_empty_inputs(self):
        result = build_citations([], [])
        assert result == []

    def test_single_citation(self):
        metadatas = [{"section": "Section 1: Intro", "clause": "1.1", "page": 1}]
        documents = ["This is the text."]
        result = build_citations(metadatas, documents)
        assert len(result) == 1
        assert result[0].section == "Section 1: Intro"
        assert result[0].clause == "1.1"
        assert result[0].page == 1
        assert result[0].source_text == "This is the text."

    def test_deduplication(self):
        metadatas = [
            {"section": "Section 1", "clause": "1.1", "page": 1},
            {"section": "Section 1", "clause": "1.1", "page": 1},  # Duplicate
        ]
        documents = ["Text A", "Text B"]
        result = build_citations(metadatas, documents)
        assert len(result) == 1

    def test_multiple_unique_citations(self):
        metadatas = [
            {"section": "Section 1", "clause": "1.1", "page": 1},
            {"section": "Section 2", "clause": "2.1", "page": 3},
            {"section": "Section 3", "clause": "3.1", "page": 5},
        ]
        documents = ["Text A", "Text B", "Text C"]
        result = build_citations(metadatas, documents)
        assert len(result) == 3

    def test_missing_clause_key(self):
        metadatas = [{"section": "Section 1", "page": 1}]
        documents = ["Text without clause."]
        result = build_citations(metadatas, documents)
        assert len(result) == 1
        assert result[0].clause == ""


class TestVerifyNoHallucinatedCitations:
    def test_safe_answer_no_mentions(self):
        """An answer with no clause/section references is always safe."""
        assert verify_no_hallucinated_citations(
            "The income limit is $2,500 per month.",
            [{"section": "Section 1", "clause": "1.1", "page": 1}],
        )

    def test_safe_answer_valid_reference(self):
        """An answer referencing a retrieved section is safe."""
        assert verify_no_hallucinated_citations(
            "According to Section 3, the limit is $2,500.",
            [{"section": "Section 3: Income", "clause": "3.1", "page": 5}],
        )

    def test_safe_answer_valid_clause(self):
        """An answer referencing a retrieved clause is safe."""
        assert verify_no_hallucinated_citations(
            "Clause 3.1.1 states the income limit.",
            [{"section": "Section 3", "clause": "3.1.1", "page": 5}],
        )

    def test_hallucinated_section(self):
        """An answer referencing a non-retrieved section is not safe."""
        assert not verify_no_hallucinated_citations(
            "Section 99 says you are eligible.",
            [{"section": "Section 1: General", "clause": "1.1", "page": 1}],
        )

    def test_hallucinated_clause(self):
        """An answer referencing a non-retrieved clause is not safe."""
        assert not verify_no_hallucinated_citations(
            "Per Clause 9.9.9, benefits are unlimited.",
            [{"section": "Section 1", "clause": "1.1", "page": 1}],
        )

    def test_hallucinated_page(self):
        """An answer referencing a non-retrieved page is not safe."""
        assert not verify_no_hallucinated_citations(
            "See Page 999 for details.",
            [{"section": "Section 1", "clause": "1.1", "page": 1}],
        )

    def test_empty_metadata_no_mentions(self):
        """No metadata and no mentions = safe."""
        assert verify_no_hallucinated_citations(
            "The income limit is $2,500.",
            [],
        )

    def test_empty_metadata_with_mentions(self):
        """No metadata but answer has mentions = not safe."""
        assert not verify_no_hallucinated_citations(
            "Section 1 says this.",
            [],
        )

    def test_valid_page_reference(self):
        """A valid page reference is safe."""
        assert verify_no_hallucinated_citations(
            "See Page 5 for more details.",
            [{"section": "Section 3", "clause": "3.1", "page": 5}],
        )


class TestCitationsToDicts:
    def test_empty_list(self):
        assert citations_to_dicts([]) == []

    def test_converts_correctly(self):
        citations = [
            Citation(section="Section 1", clause="1.1", page=1, source_text="Hello"),
            Citation(section="Section 2", clause="", page=3, source_text="World"),
        ]
        result = citations_to_dicts(citations)
        assert len(result) == 2
        assert result[0] == {
            "section": "Section 1",
            "clause": "1.1",
            "page": 1,
            "source_text": "Hello",
        }
        assert result[1]["clause"] == ""


class TestClauseMentionPattern:
    """Test the regex pattern itself."""

    def test_detects_section(self):
        matches = list(CLAUSE_MENTION_PATTERN.finditer("See Section 3.2 for details"))
        assert len(matches) >= 1

    def test_detects_clause(self):
        matches = list(CLAUSE_MENTION_PATTERN.finditer("Clause 1.2.3 states"))
        assert len(matches) >= 1

    def test_detects_page(self):
        matches = list(CLAUSE_MENTION_PATTERN.finditer("See Page 12"))
        assert len(matches) >= 1

    def test_detects_section_symbol(self):
        matches = list(CLAUSE_MENTION_PATTERN.finditer("§ 3.2.1 applies"))
        assert len(matches) >= 1

    def test_no_match_plain_text(self):
        matches = list(CLAUSE_MENTION_PATTERN.finditer("The income limit is $2,500"))
        assert len(matches) == 0
