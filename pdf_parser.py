"""
pdf_parser.py — The Extraction Engine (Phase 2).
Converts messy PDF medical records into clean text chunks
ready for the Clinical Pharmacist Agent.
"""

import re
import pdfplumber


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts and cleans text from a PDF medical report.

    Steps:
      1. Extract raw text from every page.
      2. Collapse excessive whitespace.
      3. Remove page-number artifacts.
      4. Return a single cleaned string.
    """
    raw_pages: list[str] = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                raw_pages.append(text)

    full_text = "\n\n".join(raw_pages)
    return _clean_text(full_text)


def chunk_text(text: str, max_chars: int = 3000, overlap: int = 200) -> list[str]:
    """
    Splits cleaned text into overlapping chunks for LLM context windows.
    Uses sentence boundaries when possible.
    """
    if len(text) <= max_chars:
        return [text]

    sentences = re.split(r'(?<=[.!?])\s+', text)
    chunks: list[str] = []
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) + 1 > max_chars:
            chunks.append(current_chunk.strip())
            # Keep overlap from previous chunk
            words = current_chunk.split()
            overlap_text = " ".join(words[-overlap // 6:]) if words else ""
            current_chunk = overlap_text + " " + sentence
        else:
            current_chunk += " " + sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def _clean_text(text: str) -> str:
    """Internal: normalize whitespace and strip artifacts."""
    # Remove page numbers like "Page 1 of 5", "- 1 -", etc.
    text = re.sub(r'(?i)page\s+\d+\s*(of\s+\d+)?', '', text)
    text = re.sub(r'-\s*\d+\s*-', '', text)
    # Collapse multiple newlines / spaces
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()
