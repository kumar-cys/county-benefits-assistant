"""PDF text extraction with section/clause/page metadata using PyMuPDF.

Extracts structured blocks from a policy PDF, detecting section headings
and clause numbers via font-size heuristics and regex patterns.
"""

import re
import logging
import fitz  # PyMuPDF
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class ExtractedBlock:
    """A single extracted text block with its positional metadata."""
    page: int
    section: str
    clause: str
    text: str
    font_size: float = 0.0
    is_heading: bool = False


# Patterns for detecting clause numbers like 3.2.1, A.1.b, 1.2, etc.
CLAUSE_PATTERN = re.compile(
    r"^(\d+(?:\.\d+)+(?:\.[a-z])?)\s",
    re.MULTILINE,
)

# Pattern for top-level section headings: "Section 3", "SECTION 3:", "3. Title"
SECTION_HEADING_PATTERN = re.compile(
    r"^(?:(?:SECTION|Section)\s+(\d+(?:\.\d+)*)[\s:.—-]+(.+)|(\d+(?:\.\d+)*)\.?\s+(.+))$",
    re.MULTILINE,
)


def _calculate_heading_threshold(doc: fitz.Document) -> tuple[float, float]:
    """First pass: determine median font size and heading threshold.

    Returns (median_size, heading_threshold) or (0, 0) if no text found.
    """
    all_sizes: list[float] = []
    for page in doc:
        text_dict = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)
        for block in text_dict.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if span["text"].strip():
                        all_sizes.append(span["size"])

    if not all_sizes:
        return 0.0, 0.0

    sorted_sizes = sorted(all_sizes)
    median_size = sorted_sizes[len(sorted_sizes) // 2]
    heading_threshold = median_size * 1.15  # 15% larger than median
    return median_size, heading_threshold


def _parse_document(doc: fitz.Document) -> list[ExtractedBlock]:
    """Core parsing logic shared by file-path and bytes-based extraction.

    Two-pass approach:
    1. Calculate font size statistics for heading detection
    2. Extract structured blocks with section/clause/page metadata
    """
    median_size, heading_threshold = _calculate_heading_threshold(doc)
    if median_size == 0.0:
        return []

    blocks: list[ExtractedBlock] = []
    current_section = "General"
    current_clause = ""

    for page_num, page in enumerate(doc):
        text_dict = page.get_text("dict", flags=fitz.TEXT_PRESERVE_WHITESPACE)

        for block in text_dict.get("blocks", []):
            if block.get("type") != 0:  # Skip image blocks
                continue

            block_text_parts: list[str] = []
            block_max_size = 0.0
            is_bold = False

            for line in block.get("lines", []):
                line_text = ""
                for span in line.get("spans", []):
                    text = span["text"]
                    line_text += text
                    if span["size"] > block_max_size:
                        block_max_size = span["size"]
                    if "bold" in span.get("font", "").lower() or "Bold" in span.get("font", ""):
                        is_bold = True
                block_text_parts.append(line_text)

            block_text = "\n".join(block_text_parts).strip()
            if not block_text:
                continue

            # Check if this block is a section heading
            is_heading = block_max_size >= heading_threshold or (
                is_bold and block_max_size >= median_size * 1.05
            )

            # Try to extract section heading
            section_match = SECTION_HEADING_PATTERN.match(block_text)
            if section_match and is_heading:
                if section_match.group(1):
                    sec_num = section_match.group(1)
                    sec_title = section_match.group(2).strip()
                    current_section = f"Section {sec_num}: {sec_title}"
                elif section_match.group(3):
                    sec_num = section_match.group(3)
                    sec_title = section_match.group(4).strip()
                    current_section = f"Section {sec_num}: {sec_title}"
                current_clause = ""
                continue  # Don't add heading itself as a content block

            # Check for clause numbering within the text
            clause_match = CLAUSE_PATTERN.match(block_text)
            if clause_match:
                current_clause = clause_match.group(1)

            blocks.append(ExtractedBlock(
                page=page_num + 1,  # 1-indexed
                section=current_section,
                clause=current_clause,
                text=block_text,
                font_size=block_max_size,
                is_heading=is_heading,
            ))

    return blocks


def extract_pdf(file_path: str | Path) -> list[ExtractedBlock]:
    """
    Parse a PDF file and return a list of ExtractedBlocks with
    page, section, clause, and text metadata.

    Raises ValueError for corrupted or unreadable PDFs.
    """
    try:
        doc = fitz.open(str(file_path))
    except Exception as e:
        logger.error("Failed to open PDF file '%s': %s", file_path, e)
        raise ValueError(f"Cannot open PDF file: {e}") from e

    try:
        if doc.is_encrypted:
            doc.close()
            raise ValueError("Encrypted PDFs are not supported. Please provide an unencrypted file.")
        blocks = _parse_document(doc)
        logger.info(
            "Extracted %d blocks from '%s' (%d pages)",
            len(blocks), file_path, doc.page_count,
        )
        return blocks
    finally:
        doc.close()


def extract_pdf_from_bytes(pdf_bytes: bytes, filename: str = "upload.pdf") -> list[ExtractedBlock]:
    """
    Parse a PDF from bytes (for file upload handling).

    Raises ValueError for corrupted or unreadable PDFs.
    """
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        logger.error("Failed to parse PDF bytes for '%s': %s", filename, e)
        raise ValueError(f"Cannot parse PDF: {e}") from e

    try:
        if doc.is_encrypted:
            doc.close()
            raise ValueError("Encrypted PDFs are not supported. Please provide an unencrypted file.")
        blocks = _parse_document(doc)
        logger.info(
            "Extracted %d blocks from uploaded file '%s' (%d pages)",
            len(blocks), filename, doc.page_count,
        )
        return blocks
    finally:
        doc.close()
