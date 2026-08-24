"""Full RAG pipeline: retrieve → threshold → prompt → generate → verify → cite.

This is the highest-stakes component. The pipeline enforces:
1. Similarity threshold gate (skips LLM if retrieval is weak)
2. Strict grounding prompt (LLM told to refuse if context is insufficient)
3. Post-generation verification (catches hallucinated clause numbers)
4. Programmatic citation attachment (NEVER from LLM text)
"""

import logging
import time
from dataclasses import dataclass
from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.services.embeddings import embed_query
from app.services.vector_store import search_chunks
from app.services.citation_builder import (
    build_citations,
    verify_no_hallucinated_citations,
    citations_to_dicts,
    Citation,
)

logger = logging.getLogger(__name__)
settings = get_settings()

# The system prompt is relaxed to support generic document parsing while maintaining safety
SYSTEM_PROMPT = """You are an intelligent knowledge assistant. Your role is to help 
the user understand the provided document text in clear, simple language.

STRICT RULES — NEVER VIOLATE THESE:
1. Answer ONLY using the document text provided below. Do not use any outside knowledge.
2. If the document text does not contain enough information to meaningfully answer the 
   question, respond with exactly: "I don't have enough information in the 
   current policy to answer this question."
3. NEVER invent, guess, or reference any section numbers, clause numbers, or 
   page numbers in your answer. Your job is ONLY to provide a plain-language answer based on the content.
4. Do NOT include citations, references, or source numbers in your answer. 
   Citations will be added separately by the system.
5. Use simple, clear language that the user can easily understand.
6. Be helpful and comprehensive in your answers."""

CONTEXT_TEMPLATE = """
POLICY TEXT (from the official county benefits policy manual):
---
{context}
---

{conversation_context}QUESTION: {question}"""

# The "I don't know" response — distinct phrasing so we can detect it
IDK_RESPONSE = (
    "I don't have enough information in the current policy to answer this question."
)

# Retry configuration
MAX_RETRIES = 2
RETRY_BACKOFF_BASE = 1.0  # seconds


@dataclass
class RAGResult:
    """The result of a RAG pipeline execution."""
    answer: str
    is_unknown: bool
    citations: list[Citation]
    raw_chunks: list[dict]  # For debugging / logging
    latency_ms: float = 0.0  # Total pipeline latency


async def run_rag_pipeline(
    question: str,
    active_version_id: int,
    conversation_history: list[dict] | None = None,
) -> RAGResult:
    """
    Execute the full RAG pipeline.

    Stages:
    1. EMBED the user's question
    2. RETRIEVE top-k chunks from ChromaDB (filtered to active version)
    3. THRESHOLD CHECK — if best distance > threshold, auto "I don't know"
    4. BUILD PROMPT with context + guardrails
    5. CALL LLM (with retry)
    6. VERIFY — check for hallucinated clause references
    7. ATTACH CITATIONS programmatically from chunk metadata
    """
    pipeline_start = time.monotonic()

    # ── Stage 1: Embed the question ─────────────────────────────────
    stage_start = time.monotonic()
    query_embedding = await embed_query(question)
    embed_ms = (time.monotonic() - stage_start) * 1000
    logger.info("Stage 1 EMBED: %.1fms (vector dim=%d)", embed_ms, len(query_embedding))

    # ── Stage 2: Retrieve top-k chunks ──────────────────────────────
    stage_start = time.monotonic()
    results = search_chunks(
        query_embedding=query_embedding,
        policy_version_id=active_version_id,
        k=settings.RETRIEVAL_TOP_K,
    )
    retrieve_ms = (time.monotonic() - stage_start) * 1000

    documents = results["documents"]
    metadatas = results["metadatas"]
    distances = results["distances"]

    logger.info(
        "Stage 2 RETRIEVE: %.1fms (chunks=%d, best_dist=%.4f)",
        retrieve_ms, len(documents),
        distances[0] if distances else float("inf"),
    )

    # ── Stage 3: Threshold check ────────────────────────────────────
    # Cosine distance: 0 = identical, 2 = opposite
    # If the best match is too distant, don't bother calling the LLM
    if not distances or distances[0] > settings.SIMILARITY_THRESHOLD:
        total_ms = (time.monotonic() - pipeline_start) * 1000
        logger.info(
            "Stage 3 THRESHOLD: GATE TRIGGERED (best_distance=%.4f > threshold=%.4f) total=%.1fms",
            distances[0] if distances else float("inf"),
            settings.SIMILARITY_THRESHOLD,
            total_ms,
        )
        return RAGResult(
            answer=IDK_RESPONSE,
            is_unknown=True,
            citations=[],
            raw_chunks=[],
            latency_ms=total_ms,
        )

    logger.info(
        "Stage 3 THRESHOLD: PASSED (best_distance=%.4f <= threshold=%.4f)",
        distances[0], settings.SIMILARITY_THRESHOLD,
    )

    # ── Stage 4: Build the prompt ───────────────────────────────────
    # Format retrieved chunks with their metadata for context
    context_parts = []
    for doc, meta in zip(documents, metadatas):
        section = meta.get("section", "Unknown Section")
        clause = meta.get("clause", "")
        page = meta.get("page", "?")
        header = f"[{section}"
        if clause:
            header += f", Clause {clause}"
        header += f", Page {page}]"
        context_parts.append(f"{header}\n{doc}")

    context = "\n\n---\n\n".join(context_parts)

    # Build conversation context for follow-up questions (Section 2.9)
    conversation_context = ""
    if conversation_history and len(conversation_history) > 0:
        recent = conversation_history[-2:]  # Last 1-2 turns
        conv_parts = []
        for turn in recent:
            role = turn.get("role", "user")
            content = turn.get("content", "")
            # Truncate long previous answers for cost/latency
            if len(content) > 500:
                content = content[:500] + "..."
            conv_parts.append(f"Previous {role}: {content}")
        conversation_context = "CONVERSATION CONTEXT (for follow-up questions):\n"
        conversation_context += "\n".join(conv_parts)
        conversation_context += "\n\n"

    user_message = CONTEXT_TEMPLATE.format(
        context=context,
        conversation_context=conversation_context,
        question=question,
    )

    logger.info("Stage 4 PROMPT: built with %d context chunks, conversation_history=%s",
                len(context_parts), bool(conversation_history))

    # ── Stage 5: Call the LLM (with retry) ──────────────────────────
    stage_start = time.monotonic()
    client = AsyncOpenAI(
        api_key=settings.GROQ_API_KEY,
        base_url="https://api.groq.com/openai/v1"
    )

    llm_answer = None
    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            response = await client.chat.completions.create(
                model=settings.GROQ_CHAT_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.1,  # Low temperature for factual grounding
                max_tokens=1000,
            )
            llm_answer = response.choices[0].message.content.strip()
            break
        except Exception as e:
            last_error = e
            if attempt < MAX_RETRIES - 1:
                backoff = RETRY_BACKOFF_BASE * (2 ** attempt)
                logger.warning(
                    "Stage 5 LLM: attempt %d failed (%s), retrying in %.1fs",
                    attempt + 1, str(e), backoff,
                )
                import asyncio
                await asyncio.sleep(backoff)
            else:
                logger.error("Stage 5 LLM: all %d attempts failed: %s", MAX_RETRIES, str(e))

    llm_ms = (time.monotonic() - stage_start) * 1000

    if llm_answer is None:
        total_ms = (time.monotonic() - pipeline_start) * 1000
        logger.error("Stage 5 LLM: FAILED after %d attempts (%.1fms): %s",
                      MAX_RETRIES, llm_ms, str(last_error))
        return RAGResult(
            answer=IDK_RESPONSE,
            is_unknown=True,
            citations=[],
            raw_chunks=[],
            latency_ms=total_ms,
        )

    logger.info("Stage 5 LLM: %.1fms (answer_len=%d)", llm_ms, len(llm_answer))

    # ── Stage 6: Verify — check for hallucinated citations ──────────
    # Check if the LLM snuck in clause/section numbers despite instructions
    if not verify_no_hallucinated_citations(llm_answer, metadatas):
        total_ms = (time.monotonic() - pipeline_start) * 1000
        logger.warning(
            "Stage 6 VERIFY: HALLUCINATION DETECTED — LLM referenced clause numbers "
            "not in retrieved metadata. Discarding answer. total=%.1fms", total_ms,
        )
        return RAGResult(
            answer=IDK_RESPONSE,
            is_unknown=True,
            citations=[],
            raw_chunks=[{"documents": documents, "metadatas": metadatas}],
            latency_ms=total_ms,
        )

    # Check if the LLM itself said "I don't know"
    is_unknown = _detect_idk(llm_answer)
    logger.info("Stage 6 VERIFY: PASSED (is_unknown=%s)", is_unknown)

    # ── Stage 7: Attach citations programmatically ──────────────────
    # Citations come from chunk metadata, NEVER from LLM output
    if is_unknown:
        citations = []
    else:
        citations = build_citations(metadatas, documents)

    total_ms = (time.monotonic() - pipeline_start) * 1000
    logger.info(
        "Stage 7 CITE: %d citations attached. PIPELINE COMPLETE in %.1fms "
        "(embed=%.1f, retrieve=%.1f, llm=%.1f)",
        len(citations), total_ms, embed_ms, retrieve_ms, llm_ms,
    )

    return RAGResult(
        answer=llm_answer,
        is_unknown=is_unknown,
        citations=citations,
        raw_chunks=[{"documents": documents, "metadatas": metadatas}],
        latency_ms=total_ms,
    )


def _detect_idk(answer: str) -> bool:
    """
    Detect if the LLM's answer is an "I don't know" response.
    Checks for the exact phrase and common variations.
    """
    answer_lower = answer.lower().strip()

    idk_phrases = [
        "i don't have enough information",
        "i don't know",
        "the policy does not contain",
        "the policy text does not contain",
        "the provided policy text does not",
        "not enough information in the current policy",
        "i cannot find",
        "the policy doesn't address",
        "this information is not covered",
        "no relevant information",
    ]

    return any(phrase in answer_lower for phrase in idk_phrases)
