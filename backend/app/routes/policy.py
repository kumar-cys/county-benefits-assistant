"""Policy upload, versioning, and management endpoints."""

import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_admin
from app.database import get_db
from app.models import AdminUser, PolicyChunk, PolicyVersion
from app.schemas import PolicyUploadResponse, PolicyVersionSchema
from app.services.pdf_parser import extract_pdf_from_bytes
from app.services.chunker import chunk_blocks
from app.services.embeddings import embed_texts
from app.services.vector_store import add_chunks_to_vectordb, delete_by_version

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/policy")


@router.post("/upload", response_model=PolicyUploadResponse)
async def upload_policy(
    file: UploadFile = File(...),
    version_label: str = Form(...),
    effective_date: str = Form(None),
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    """
    Upload a policy PDF and trigger the full ingestion pipeline:
    1. Parse PDF with PyMuPDF (section/clause/page extraction)
    2. Chunk by clause boundaries
    3. Embed with text-embedding-3-small
    4. Store in ChromaDB + SQLite

    The new version is set to 'active', archiving any previous active version.
    """
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    pdf_bytes = await file.read()
    if len(pdf_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file")

    # Archive current active version
    result = await db.execute(
        select(PolicyVersion).where(PolicyVersion.status == "active")
    )
    current_active = result.scalar_one_or_none()
    if current_active:
        current_active.status = "archived"

    # Create new version record
    new_version = PolicyVersion(
        version_label=version_label,
        effective_date=effective_date,
        status="active",
        uploaded_by=admin.username,
    )
    db.add(new_version)
    await db.flush()

    # ── Step 1: Parse PDF ───────────────────────────────────────────
    logger.info("Parsing PDF: %s", file.filename)
    blocks = extract_pdf_from_bytes(pdf_bytes, file.filename)
    if not blocks:
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    logger.info("Extracted %d text blocks", len(blocks))

    # ── Step 2: Chunk by clause ─────────────────────────────────────
    chunks = chunk_blocks(blocks, new_version.id)
    logger.info("Created %d chunks", len(chunks))

    if not chunks:
        raise HTTPException(status_code=400, detail="No chunks created from PDF")

    # ── Step 3: Embed ───────────────────────────────────────────────
    texts_to_embed = [chunk.text for chunk in chunks]
    logger.info("Embedding %d chunks...", len(texts_to_embed))
    embeddings = await embed_texts(texts_to_embed)

    # ── Step 4: Store in ChromaDB + SQLite ──────────────────────────
    add_chunks_to_vectordb(chunks, embeddings)

    # Store metadata in SQLite
    for chunk in chunks:
        db_chunk = PolicyChunk(
            policy_version_id=new_version.id,
            chunk_id=chunk.chunk_id,
            section=chunk.section,
            clause=chunk.clause,
            page=chunk.page,
            text=chunk.text,
        )
        db.add(db_chunk)

    await db.commit()

    logger.info(
        "Policy upload complete: version=%s, chunks=%d",
        version_label, len(chunks),
    )

    return PolicyUploadResponse(
        version_id=new_version.id,
        version_label=version_label,
        chunks_created=len(chunks),
        status="active",
    )


@router.get("/versions", response_model=list[PolicyVersionSchema])
async def list_versions(db: AsyncSession = Depends(get_db)):
    """List all policy versions with chunk counts."""
    result = await db.execute(
        select(
            PolicyVersion,
            func.count(PolicyChunk.id).label("chunk_count"),
        )
        .outerjoin(PolicyChunk)
        .group_by(PolicyVersion.id)
        .order_by(PolicyVersion.created_at.desc())
    )
    rows = result.all()

    return [
        PolicyVersionSchema(
            id=row[0].id,
            version_label=row[0].version_label,
            effective_date=row[0].effective_date,
            status=row[0].status,
            uploaded_by=row[0].uploaded_by,
            created_at=row[0].created_at,
            chunk_count=row[1],
        )
        for row in rows
    ]


@router.post("/versions/{version_id}/activate")
async def activate_version(
    version_id: int,
    db: AsyncSession = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    """Set a specific version as active, archiving all others."""
    result = await db.execute(
        select(PolicyVersion).where(PolicyVersion.id == version_id)
    )
    version = result.scalar_one_or_none()
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")

    # Archive all versions
    all_result = await db.execute(select(PolicyVersion))
    all_versions = all_result.scalars().all()
    for v in all_versions:
        v.status = "archived"

    # Activate the selected version
    version.status = "active"
    await db.commit()

    return {"message": f"Version '{version.version_label}' is now active"}
