"""FastAPI application — entry point."""

import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import engine, async_session
from app.models import Base
from app.seed_data import seed_all
from app.routes import ask, policy, feedback, conversations, admin

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-30s | %(levelname)-7s | %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: create tables, seed data. Shutdown: dispose engine."""
    logger.info("Starting County Benefits AI Assistant...")

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created/verified")

    # Seed default data
    async with async_session() as db:
        await seed_all(db)
    logger.info("Seed data loaded")

    yield

    # Shutdown
    await engine.dispose()
    logger.info("Shutdown complete")


app = FastAPI(
    title="County Benefits AI Assistant",
    description=(
        "RAG-powered assistant for county benefits questions. "
        "Answers with exact policy citations from chunk metadata — "
        "never LLM-generated."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# ── Request logging middleware ───────────────────────────────────────
@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log every request with method, path, status, and latency."""
    start = time.monotonic()
    response = await call_next(request)
    latency_ms = (time.monotonic() - start) * 1000

    # Skip health check noise
    if request.url.path != "/health":
        logger.info(
            "%s %s → %d (%.1fms)",
            request.method,
            request.url.path,
            response.status_code,
            latency_ms,
        )

    return response


# ── Global exception handler ────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch unhandled exceptions and return structured JSON errors."""
    logger.error(
        "Unhandled exception on %s %s: %s",
        request.method, request.url.path, str(exc),
        exc_info=True,
    )
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred. Please try again later.",
            "error_type": type(exc).__name__,
        },
    )


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ask.router, tags=["Questions"])
app.include_router(policy.router, tags=["Policy Management"])
app.include_router(feedback.router, tags=["Feedback"])
app.include_router(conversations.router, tags=["Conversations"])
app.include_router(admin.router, tags=["Admin"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "County Benefits AI Assistant"}
