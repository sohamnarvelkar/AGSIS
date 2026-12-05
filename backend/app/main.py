"""
AGSIS - FastAPI Application Entry Point
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import logger
from app.database.session import init_db
from app.api import auth, profile, schemes, workflow, documents, assistant, admin, eligibility, roadmap

# ─── Lifespan ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"LLM Provider: {settings.LLM_PROVIDER} | Model: {settings.LLM_MODEL}")
    logger.info(f"LLM Available: {settings.llm_available}")
    logger.info(f"LangSmith Tracing: {settings.LANGSMITH_TRACING}")
    logger.info(f"Demo Mode: {settings.DEMO_MODE_ENABLED}")

    # Initialize database and seed verified schemes
    await init_db()
    from app.database.session import AsyncSessionLocal
    from app.services.scheme_service import ensure_schemes_seeded
    async with AsyncSessionLocal() as db:
        seeded = await ensure_schemes_seeded(db)
        if seeded:
            logger.info(f"Seeded {seeded} verified schemes into database")
    logger.info("Database initialized")

    # Create temp upload directory
    import os
    os.makedirs(settings.TEMP_UPLOAD_DIR, exist_ok=True)

    yield

    logger.info("AGSIS shutting down")


# ─── App ─────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="AGSIS - Autonomous Government Scheme Intelligence System",
    description=(
        "AI-powered platform helping Indian citizens discover government welfare schemes, "
        "assess indicative eligibility and prepare for applications. "
        "\n\n**DISCLAIMER**: AGSIS provides AI-assisted guidance only. "
        "Final eligibility and benefit approval rests with the government authority."
    ),
    version=settings.APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# ─── CORS ────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Global Exception Handler ────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    detail = (
        f"Internal server error: {type(exc).__name__}: {str(exc)}"
        if settings.DEBUG
        else "An internal error occurred. Please try again."
    )
    return JSONResponse(
        status_code=500,
        content={"detail": detail},
    )

# ─── Routers ─────────────────────────────────────────────────────────────────

app.include_router(auth.router, prefix="/api")
app.include_router(profile.router, prefix="/api")
app.include_router(schemes.router, prefix="/api")
app.include_router(workflow.router, prefix="/api")
app.include_router(documents.router, prefix="/api")
app.include_router(assistant.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(eligibility.router, prefix="/api")
app.include_router(roadmap.router, prefix="/api")

# ─── Health Check ────────────────────────────────────────────────────────────

@app.get("/api/health", tags=["Health"])
async def health():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "llm_available": settings.llm_available,
        "demo_mode": settings.DEMO_MODE_ENABLED,
    }


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "AGSIS API is running",
        "docs": "/api/docs",
        "health": "/api/health",
    }
