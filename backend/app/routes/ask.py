"""POST /ask — the main RAG question-answering endpoint."""

import logging
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import (
    Conversation,
    Message,
    PolicyVersion,
    UnansweredQuestion,
)
from app.schemas import AskRequest, AskResponse, CitationSchema, ContactReferralSchema
from app.services.rag_pipeline import run_rag_pipeline
from app.services.citation_builder import citations_to_dicts
from app.services.contact_router import find_contact

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/ask", response_model=AskResponse)
async def ask_question(request: AskRequest, db: AsyncSession = Depends(get_db)):
    """
    Submit a benefits question, get a grounded answer with programmatic citations.

    Flow:
    1. Find or create conversation by session_id
    2. Get the active policy version
    3. Gather recent conversation history for follow-up context
    4. Run the RAG pipeline
    5. Store the user message and assistant response
    6. If unknown → log to unanswered_questions + attach contact referral
    """

    # ── 1. Find or create conversation ──────────────────────────────
    result = await db.execute(
        select(Conversation).where(Conversation.session_id == request.session_id)
    )
    conversation = result.scalar_one_or_none()

    if conversation is None:
        conversation = Conversation(session_id=request.session_id)
        db.add(conversation)
        await db.flush()

    # ── 2. Get active policy version ────────────────────────────────
    result = await db.execute(
        select(PolicyVersion).where(PolicyVersion.status == "active")
    )
    active_version = result.scalar_one_or_none()

    if active_version is None:
        # No policy uploaded yet — return a helpful message
        user_msg = Message(
            conversation_id=conversation.id,
            role="user",
            content=request.question,
        )
        db.add(user_msg)

        assistant_msg = Message(
            conversation_id=conversation.id,
            role="assistant",
            content="No policy document has been uploaded yet. Please ask an administrator to upload the county benefits policy manual.",
            is_unknown=True,
        )
        db.add(assistant_msg)
        await db.commit()
        await db.refresh(assistant_msg)

        contact = await find_contact(request.question, db)
        return AskResponse(
            answer=assistant_msg.content,
            is_unknown=True,
            citations=[],
            contact_referral=ContactReferralSchema(**contact),
            message_id=assistant_msg.id,
        )

    # ── 3. Gather conversation history for follow-up context ────────
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.desc())
        .limit(4)  # Last 2 turns (2 user + 2 assistant messages)
    )
    recent_messages = result.scalars().all()
    conversation_history = [
        {"role": msg.role, "content": msg.content}
        for msg in reversed(recent_messages)
    ]

    # ── 4. Store user message ───────────────────────────────────────
    user_msg = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.question,
    )
    db.add(user_msg)
    await db.flush()

    # ── 5. Run RAG pipeline ─────────────────────────────────────────
    rag_result = await run_rag_pipeline(
        question=request.question,
        active_version_id=active_version.id,
        conversation_history=conversation_history if conversation_history else None,
    )

    # ── 6. Store assistant response ─────────────────────────────────
    citation_dicts = citations_to_dicts(rag_result.citations)

    assistant_msg = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=rag_result.answer,
        cited_chunks=citation_dicts if citation_dicts else None,
        is_unknown=rag_result.is_unknown,
    )
    db.add(assistant_msg)

    # ── 7. Handle unknown case ──────────────────────────────────────
    contact_referral = None
    if rag_result.is_unknown:
        unanswered = UnansweredQuestion(
            question_text=request.question,
            session_id=request.session_id,
        )
        db.add(unanswered)

        contact = await find_contact(request.question, db)
        contact_referral = ContactReferralSchema(**contact)

    await db.commit()
    await db.refresh(assistant_msg)

    # ── 8. Build response ───────────────────────────────────────────
    citations = [
        CitationSchema(
            section=c.section,
            clause=c.clause,
            page=c.page,
            source_text=c.source_text,
        )
        for c in rag_result.citations
    ]

    return AskResponse(
        answer=rag_result.answer,
        is_unknown=rag_result.is_unknown,
        citations=citations,
        contact_referral=contact_referral,
        message_id=assistant_msg.id,
    )
