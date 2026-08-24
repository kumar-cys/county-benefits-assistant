"""POST /feedback — helpful / not-helpful feedback on answers."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Feedback, Message
from app.schemas import FeedbackRequest, FeedbackResponse

router = APIRouter()


@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest, db: AsyncSession = Depends(get_db)):
    """Submit helpful/not-helpful feedback for a specific assistant message."""

    # Verify the message exists and is an assistant message
    result = await db.execute(
        select(Message).where(Message.id == request.message_id)
    )
    message = result.scalar_one_or_none()
    if message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    if message.role != "assistant":
        raise HTTPException(status_code=400, detail="Can only submit feedback on assistant messages")

    # Check if feedback already exists
    result = await db.execute(
        select(Feedback).where(Feedback.message_id == request.message_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        # Update existing feedback
        existing.helpful = request.helpful
        await db.commit()
        await db.refresh(existing)
        return FeedbackResponse(
            id=existing.id,
            message_id=existing.message_id,
            helpful=existing.helpful,
            created_at=existing.created_at,
        )

    # Create new feedback
    feedback = Feedback(
        message_id=request.message_id,
        helpful=request.helpful,
    )
    db.add(feedback)
    await db.commit()
    await db.refresh(feedback)

    return FeedbackResponse(
        id=feedback.id,
        message_id=feedback.message_id,
        helpful=feedback.helpful,
        created_at=feedback.created_at,
    )
