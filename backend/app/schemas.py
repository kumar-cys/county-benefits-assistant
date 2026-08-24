"""Pydantic schemas for API request/response validation."""

from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── Ask ──────────────────────────────────────────────────────────────────

class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    session_id: str = Field(..., min_length=1, max_length=64)


class CitationSchema(BaseModel):
    section: str
    clause: Optional[str] = None
    page: int
    source_text: str


class ContactReferralSchema(BaseModel):
    office_name: str
    contact_info: str
    topic: Optional[str] = None


class AskResponse(BaseModel):
    answer: str
    is_unknown: bool
    citations: list[CitationSchema]
    contact_referral: Optional[ContactReferralSchema] = None
    message_id: int


# ── Feedback ─────────────────────────────────────────────────────────────

class FeedbackRequest(BaseModel):
    message_id: int
    helpful: bool


class FeedbackResponse(BaseModel):
    id: int
    message_id: int
    helpful: bool
    created_at: datetime


# ── Conversations ────────────────────────────────────────────────────────

class MessageSchema(BaseModel):
    id: int
    role: str
    content: str
    citations: list[CitationSchema] = []
    is_unknown: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class ConversationSchema(BaseModel):
    session_id: str
    messages: list[MessageSchema]


# ── Policy ───────────────────────────────────────────────────────────────

class PolicyVersionSchema(BaseModel):
    id: int
    version_label: str
    effective_date: Optional[str] = None
    status: str
    uploaded_by: Optional[str] = None
    created_at: datetime
    chunk_count: int = 0

    model_config = {"from_attributes": True}


class PolicyUploadResponse(BaseModel):
    version_id: int
    version_label: str
    chunks_created: int
    status: str


# ── Admin ────────────────────────────────────────────────────────────────

class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UnansweredQuestionSchema(BaseModel):
    id: int
    question_text: str
    session_id: Optional[str] = None
    created_at: datetime
    resolved: bool

    model_config = {"from_attributes": True}


class StatsSchema(BaseModel):
    total_questions: int
    total_answered: int
    total_unknown: int
    unknown_rate: float
    total_feedback: int
    helpful_count: int
    not_helpful_count: int
    helpfulness_rate: float
    recent_days: int = 30
