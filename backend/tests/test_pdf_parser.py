"""Tests for PDF parser — text extraction, section/clause detection, error handling."""

import os
import pytest
from app.services.pdf_parser import (
    extract_pdf,
    extract_pdf_from_bytes,
    ExtractedBlock,
    CLAUSE_PATTERN,
    SECTION_HEADING_PATTERN,
)


# Path to the mock policy PDF
MOCK_PDF_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "mock_data", "county_benefits_policy.pdf"
)
TEST_PDF_PATH = os.path.join(os.path.dirname(__file__), "..", "test_policy.pdf")


class TestClausePattern:
    """Test the regex patterns used for clause/section detection."""

    def test_simple_clause(self):
        assert CLAUSE_PATTERN.match("1.1 Some text")

    def test_nested_clause(self):
        assert CLAUSE_PATTERN.match("3.2.1 A household is eligible")

    def test_deep_clause(self):
        assert CLAUSE_PATTERN.match("1.1.3.a Some detail")

    def test_no_match_plain_text(self):
        assert not CLAUSE_PATTERN.match("This is just text")

    def test_no_match_single_number(self):
        assert not CLAUSE_PATTERN.match("42 is a number")


class TestSectionHeadingPattern:
    """Test section heading regex detection."""

    def test_section_with_colon(self):
        m = SECTION_HEADING_PATTERN.match("Section 1: General Provisions")
        assert m is not None

    def test_section_uppercase(self):
        m = SECTION_HEADING_PATTERN.match("SECTION 3: Income and Asset Limits")
        assert m is not None

    def test_numbered_heading(self):
        m = SECTION_HEADING_PATTERN.match("1. General Provisions")
        assert m is not None

    def test_no_match_plain_text(self):
        m = SECTION_HEADING_PATTERN.match("This is regular paragraph text.")
        assert m is None


class TestExtractPdf:
    """Test PDF extraction from file path."""

    @pytest.fixture(autouse=True)
    def check_pdf_exists(self):
        """Skip tests if mock PDF is not available."""
        if not os.path.exists(MOCK_PDF_PATH) and not os.path.exists(TEST_PDF_PATH):
            pytest.skip("No test PDF available")
        self.pdf_path = MOCK_PDF_PATH if os.path.exists(MOCK_PDF_PATH) else TEST_PDF_PATH

    def test_returns_list_of_blocks(self):
        blocks = extract_pdf(self.pdf_path)
        assert isinstance(blocks, list)
        assert len(blocks) > 0

    def test_blocks_have_required_fields(self):
        blocks = extract_pdf(self.pdf_path)
        for block in blocks:
            assert isinstance(block, ExtractedBlock)
            assert isinstance(block.page, int)
            assert block.page >= 1
            assert isinstance(block.section, str)
            assert len(block.section) > 0
            assert isinstance(block.text, str)
            assert len(block.text) > 0

    def test_pages_are_sequential(self):
        blocks = extract_pdf(self.pdf_path)
        pages = [b.page for b in blocks]
        # Pages should be non-decreasing (blocks on same page, then next)
        for i in range(1, len(pages)):
            assert pages[i] >= pages[i - 1], f"Page {pages[i]} < {pages[i - 1]} at index {i}"

    def test_sections_detected(self):
        blocks = extract_pdf(self.pdf_path)
        sections = set(b.section for b in blocks)
        # Should have more than just "General"
        assert len(sections) > 1, f"Only found sections: {sections}"

    def test_clauses_detected(self):
        blocks = extract_pdf(self.pdf_path)
        clauses = [b.clause for b in blocks if b.clause]
        assert len(clauses) > 0, "No clauses detected in the PDF"


class TestExtractPdfFromBytes:
    """Test PDF extraction from bytes."""

    @pytest.fixture(autouse=True)
    def check_pdf_exists(self):
        if not os.path.exists(MOCK_PDF_PATH) and not os.path.exists(TEST_PDF_PATH):
            pytest.skip("No test PDF available")
        self.pdf_path = MOCK_PDF_PATH if os.path.exists(MOCK_PDF_PATH) else TEST_PDF_PATH

    def test_bytes_extraction_matches_file(self):
        file_blocks = extract_pdf(self.pdf_path)

        with open(self.pdf_path, "rb") as f:
            pdf_bytes = f.read()
        bytes_blocks = extract_pdf_from_bytes(pdf_bytes, "test.pdf")

        assert len(file_blocks) == len(bytes_blocks)
        for fb, bb in zip(file_blocks, bytes_blocks):
            assert fb.page == bb.page
            assert fb.section == bb.section
            assert fb.clause == bb.clause
            assert fb.text == bb.text


class TestExtractPdfErrorHandling:
    """Test error cases."""

    def test_nonexistent_file(self):
        with pytest.raises(ValueError, match="Cannot open PDF"):
            extract_pdf("/nonexistent/path/to/file.pdf")

    def test_invalid_bytes(self):
        with pytest.raises(ValueError, match="Cannot parse PDF"):
            extract_pdf_from_bytes(b"this is not a pdf", "bad.pdf")

    def test_empty_bytes(self):
        with pytest.raises(ValueError, match="Cannot parse PDF"):
            extract_pdf_from_bytes(b"", "empty.pdf")
