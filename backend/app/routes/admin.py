"""Admin endpoints — login, unanswered questions, stats."""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_access_token, verify_password, get_current_admin
from app.database import get_db
from app.models import (
    AdminUser,
    Feedback,
    Message,
    UnansweredQuestion,
)
from app.schemas import (
    AdminLoginRequest,
    AdminLoginResponse,
    StatsSchema,
    UnansweredQuestionSchema,
)

router = APIRouter(prefix="/admin")


@router.post("/login", response_model=AdminLoginResponse)
async def admin_login(request: AdminLoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate admin user and return a JWT token."""
    result = await db.execute(
        select(AdminUser).where(AdminUser.username == request.username)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_access_token({"sub": user.username})
    return AdminLoginResponse(access_token=token)


@router.get("/unanswered", response_model=list[UnansweredQuestionSchema])
async def list_unanswered(
    resolved: bool = False,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    """List unanswered questions, optionally filtered by resolved status."""
    result = await db.execute(
        select(UnansweredQuestion)
        .where(UnansweredQuestion.resolved == resolved)
        .order_by(UnansweredQuestion.created_at.desc())
    )
    questions = result.scalars().all()

    return [
        UnansweredQuestionSchema(
            id=q.id,
            question_text=q.question_text,
            session_id=q.session_id,
            created_at=q.created_at,
            resolved=q.resolved,
        )
        for q in questions
    ]


@router.post("/unanswered/{question_id}/resolve")
async def resolve_question(
    question_id: int,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    """Mark an unanswered question as resolved."""
    result = await db.execute(
        select(UnansweredQuestion).where(UnansweredQuestion.id == question_id)
    )
    question = result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    question.resolved = True
    await db.commit()
    return {"message": "Question marked as resolved"}


@router.get("/stats", response_model=StatsSchema)
async def get_stats(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    """Get dashboard statistics for the last N days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    # Total assistant messages (= total questions answered)
    result = await db.execute(
        select(func.count(Message.id)).where(
            and_(
                Message.role == "assistant",
                Message.created_at >= cutoff,
            )
        )
    )
    total_questions = result.scalar() or 0

    # Unknown count
    result = await db.execute(
        select(func.count(Message.id)).where(
            and_(
                Message.role == "assistant",
                Message.is_unknown == True,
                Message.created_at >= cutoff,
            )
        )
    )
    total_unknown = result.scalar() or 0
    total_answered = total_questions - total_unknown

    # Feedback stats
    result = await db.execute(
        select(func.count(Feedback.id)).where(Feedback.created_at >= cutoff)
    )
    total_feedback = result.scalar() or 0

    result = await db.execute(
        select(func.count(Feedback.id)).where(
            and_(
                Feedback.helpful == True,
                Feedback.created_at >= cutoff,
            )
        )
    )
    helpful_count = result.scalar() or 0
    not_helpful_count = total_feedback - helpful_count

    return StatsSchema(
        total_questions=total_questions,
        total_answered=total_answered,
        total_unknown=total_unknown,
        unknown_rate=round(total_unknown / max(total_questions, 1) * 100, 1),
        total_feedback=total_feedback,
        helpful_count=helpful_count,
        not_helpful_count=not_helpful_count,
        helpfulness_rate=round(helpful_count / max(total_feedback, 1) * 100, 1),
        recent_days=days,
    )
