"""GET /conversations/{session_id} — retrieve conversation history."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Conversation, Message
from app.schemas import CitationSchema, ConversationSchema, MessageSchema

router = APIRouter()


@router.get("/conversations/{session_id}", response_model=ConversationSchema)
async def get_conversation(session_id: str, db: AsyncSession = Depends(get_db)):
    """Retrieve the full conversation history for a session."""

    result = await db.execute(
        select(Conversation).where(Conversation.session_id == session_id)
    )
    conversation = result.scalar_one_or_none()

    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
    )
    messages = result.scalars().all()

    message_schemas = []
    for msg in messages:
        citations = []
        if msg.cited_chunks:
            for chunk in msg.cited_chunks:
                citations.append(CitationSchema(
                    section=chunk.get("section", ""),
                    clause=chunk.get("clause", ""),
                    page=chunk.get("page", 0),
                    source_text=chunk.get("source_text", ""),
                ))

        message_schemas.append(MessageSchema(
            id=msg.id,
            role=msg.role,
            content=msg.content,
            citations=citations,
            is_unknown=msg.is_unknown,
            created_at=msg.created_at,
        ))

    return ConversationSchema(
        session_id=session_id,
        messages=message_schemas,
    )
