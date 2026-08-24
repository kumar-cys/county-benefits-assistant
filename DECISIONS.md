# Decisions

## Architecture Choices

**RAG Framework**: We chose to implement a custom RAG (Retrieval-Augmented Generation) pipeline instead of relying heavily on a monolithic framework like LangChain or LlamaIndex. This ensures we have full control over the metadata preservation, chunking boundaries, and the citation builder, which must be perfectly accurate for policy evidence.

**Vector Database**: ChromaDB was selected because it is lightweight, runs locally with no extra infrastructure overhead, and allows us to persist embeddings directly to disk (`./data/chroma`).

**Similarity Threshold**: We enforce a strict threshold (e.g., 0.35 with text-embedding-3-small cosine similarity) to ensure the LLM is only given highly relevant text. If no retrieved chunks meet the threshold, the system fails over to a human referral rather than hallucinating.

**Chunking Strategy**: We extract text block-by-block and chunk based on explicit clause and section boundaries from the PDF. Page numbers are preserved on every chunk.

**Citation Strategy**: Citations are derived exclusively from the metadata of the retrieved chunks. The LLM is instructed to use the source material, and the pipeline strictly maps the retrieved chunks back to their exact section/clause/page.

**Policy Versioning**: The database supports multiple policy versions with active/archived statuses. A new upload archives the previous version, preventing downtime and allowing historical auditing.

## What Was Cut

The following features were intentionally excluded from this release to focus on the core capability of safely querying the policy:

- **Automatic benefit approval**: The assistant cannot approve or deny benefits. It can only inform the user of the policy. (Reasoning: High legal risk, requires robust human-in-the-loop and external systems).
- **Autonomous case decisions**: The AI cannot evaluate a citizen's specific circumstances to make a binding determination.
- **External web search**: The RAG pipeline is strictly limited to the ingested policy documents. It does not browse the web.
- **Legal advice**: The system is designed to provide policy information, not legal counsel.
- **Automatic modification of citizen records**: The assistant is read-only and does not integrate with any CMS to update citizen files.

## Limitations

- **OCR limitations**: The PDF parser relies on selectable text. Scanned images without OCR will not be processed correctly.
- **Ambiguous policy language**: If the policy itself is contradictory or vague, the LLM may struggle to provide a definitive answer.
- **Unsupported questions**: The system is designed strictly for county benefits. Unrelated questions will trigger the unknown fallback.
- **LLM dependency**: The answer generation quality is bottlenecked by the capability of the underlying OpenAI model.
- **Retrieval limitations**: Pure semantic search may struggle with highly specific keyword queries (like exact form numbers) unless hybrid search is introduced in the future.
- **Policy formatting assumptions**: The clause and section extractor expects standard numbering (e.g., "Section 1", "1.1"). Unconventional formats may fall back to page-level citations.
