"""AGSIS - Admin & Knowledge Base Management Router"""
import logging
import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.session import get_db
from app.models.models import Scheme, SchemeSource, User
from app.schemas.schemas import SchemeCreate, IngestRequest
from app.core.config import settings
from app.core.security import get_current_user_id
from app.rag.ingestor import (
    ingest_schemes,
    ingest_official_document,
    extract_text_from_pdf_bytes,
    extract_text_from_url,
    delete_scheme_vectors,
    get_collection_status,
)
from app.rag.retriever import retrieve_scheme_evidence, generate_evidence_backed_answer
from app.services.scheme_service import get_all_schemes_from_db, serialize_scheme, ensure_schemes_seeded
from app.agents.verification import _is_official_source

router = APIRouter(prefix="/admin", tags=["Admin & Knowledge Base"])
logger = logging.getLogger("agsis.api.admin")


class UrlIngestRequest(BaseModel):
    scheme_id: str
    source_url: str
    source_title: Optional[str] = None


class RagQueryRequest(BaseModel):
    query: str
    state: Optional[str] = None
    category: Optional[str] = None
    jurisdiction: Optional[str] = None
    language: str = "en"
    top_k: int = 5


async def verify_admin(user_id: str = Depends(get_current_user_id), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    if not user.is_admin and not (settings.DEMO_MODE_ENABLED and user.is_demo):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin privileges required")
    return user


@router.get("/schemes", response_model=dict)
async def list_admin_schemes(
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all schemes with verification & freshness metadata."""
    schemes = await get_all_schemes_from_db(db, active_only=False)
    stale_count = sum(1 for s in schemes if not s.get("is_fresh", False))
    verified_count = sum(1 for s in schemes if s.get("verification_status") == "VERIFIED")
    return {
        "items": schemes,
        "total": len(schemes),
        "verified_count": verified_count,
        "stale_count": stale_count,
    }


@router.post("/schemes", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_scheme(
    scheme_data: SchemeCreate,
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Add a new scheme to the database and index it in ChromaDB."""
    await ensure_schemes_seeded(db)
    scheme_id = f"SCHEME-{str(uuid.uuid4())[:8].upper()}"
    now = datetime.now(timezone.utc)
    is_official = _is_official_source(scheme_data.official_source_url or "")

    scheme = Scheme(
        id=scheme_id,
        scheme_name=scheme_data.scheme_name,
        department=scheme_data.department,
        category=scheme_data.category,
        jurisdiction=scheme_data.jurisdiction,
        applicable_state=scheme_data.applicable_state or "all",
        description=scheme_data.description,
        benefits=scheme_data.benefits,
        target_beneficiaries=scheme_data.target_beneficiaries or [],
        eligibility_summary=scheme_data.eligibility_summary,
        eligibility_rules=scheme_data.eligibility_rules or {},
        application_procedure=scheme_data.application_procedure,
        official_portal_url=scheme_data.official_portal_url,
        required_documents=scheme_data.required_documents or [],
        official_source_url=scheme_data.official_source_url,
        source_title=scheme_data.scheme_name,
        last_verified_date=now if is_official else None,
        verification_status="VERIFIED" if is_official else "PENDING",
        is_active=True,
    )
    db.add(scheme)
    if scheme_data.official_source_url:
        db.add(SchemeSource(
            scheme_id=scheme_id,
            source_url=scheme_data.official_source_url,
            source_title=scheme_data.scheme_name,
            source_type="official_portal",
            is_official=is_official,
            retrieved_at=now,
        ))
    await db.commit()
    await db.refresh(scheme)

    serialized = serialize_scheme(scheme)
    await ingest_schemes([serialized], force_rebuild=False)
    logger.info(f"Admin {user.email} created scheme {scheme_id}")
    return {"message": "Scheme added and indexed", "scheme": serialized}


@router.put("/schemes/{scheme_id}", response_model=dict)
async def update_scheme(
    scheme_id: str,
    scheme_data: SchemeCreate,
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update a scheme in the database and re-index it in ChromaDB."""
    result = await db.execute(select(Scheme).where(Scheme.id == scheme_id))
    scheme = result.scalar_one_or_none()
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found")

    for field, val in scheme_data.model_dump(exclude_unset=True).items():
        if hasattr(scheme, field):
            setattr(scheme, field, val)
    await db.commit()
    await db.refresh(scheme)

    serialized = serialize_scheme(scheme)
    await ingest_schemes([serialized], force_rebuild=False)
    return {"message": f"Scheme {scheme_id} updated and re-indexed", "scheme": serialized}


@router.post("/schemes/{scheme_id}/verify", response_model=dict)
async def verify_scheme(
    scheme_id: str,
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Mark a scheme source as verified and refresh its last_verified_date."""
    result = await db.execute(select(Scheme).where(Scheme.id == scheme_id))
    scheme = result.scalar_one_or_none()
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found")

    scheme.verification_status = "VERIFIED"
    scheme.last_verified_date = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(scheme)

    serialized = serialize_scheme(scheme)
    await ingest_schemes([serialized], force_rebuild=False)
    return {"message": f"Scheme {scheme_id} marked VERIFIED", "scheme": serialized}


@router.delete("/schemes/{scheme_id}", response_model=dict)
async def delete_scheme(
    scheme_id: str,
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Delete a scheme from the database and remove its vectors from ChromaDB."""
    result = await db.execute(select(Scheme).where(Scheme.id == scheme_id))
    scheme = result.scalar_one_or_none()
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found")

    await db.delete(scheme)
    await db.commit()
    delete_scheme_vectors(scheme_id)
    return {"message": f"Scheme {scheme_id} deleted from database and vector index"}


@router.post("/knowledge-base/upload-pdf", response_model=dict)
async def upload_official_pdf(
    scheme_id: str = Form(...),
    source_url: str = Form(""),
    source_title: str = Form(""),
    file: UploadFile = File(...),
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Extract text from an official scheme PDF (PyMuPDF), clean, chunk, and index into ChromaDB."""
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported for knowledge base ingestion")

    result = await db.execute(select(Scheme).where(Scheme.id == scheme_id))
    scheme = result.scalar_one_or_none()
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{scheme_id}' not found")

    pdf_bytes = await file.read()
    extracted = extract_text_from_pdf_bytes(pdf_bytes)
    if not extracted["text"]:
        raise HTTPException(status_code=400, detail="Could not extract text from PDF")

    ingest_res = await ingest_official_document(
        scheme=serialize_scheme(scheme),
        extracted_text=extracted["text"],
        source_url=source_url or scheme.official_source_url or "",
        source_title=source_title or extracted["title"] or file.filename or scheme.scheme_name,
        section_name="official_pdf",
    )
    return {
        "message": "Official PDF extracted, chunked, and indexed into ChromaDB",
        "page_count": extracted["page_count"],
        "char_count": extracted["char_count"],
        "text_preview": extracted["text"][:600],
        **ingest_res,
    }


@router.post("/knowledge-base/ingest-url", response_model=dict)
async def ingest_official_url(
    req: UrlIngestRequest,
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Fetch an official webpage/PDF URL, verify domain, clean, chunk, and index into ChromaDB."""
    result = await db.execute(select(Scheme).where(Scheme.id == req.scheme_id))
    scheme = result.scalar_one_or_none()
    if not scheme:
        raise HTTPException(status_code=404, detail=f"Scheme '{req.scheme_id}' not found")

    if not _is_official_source(req.source_url):
        raise HTTPException(
            status_code=400,
            detail="URL is not on the approved official government domain allowlist (*.gov.in, *.nic.in, etc.)",
        )

    extracted = await extract_text_from_url(req.source_url)
    ingest_res = await ingest_official_document(
        scheme=serialize_scheme(scheme),
        extracted_text=extracted["text"],
        source_url=extracted["url"],
        source_title=req.source_title or extracted["title"],
        section_name="official_web",
    )
    return {
        "message": "Official URL extracted, chunked, and indexed into ChromaDB",
        "char_count": extracted["char_count"],
        "text_preview": extracted["text"][:600],
        **ingest_res,
    }


@router.post("/knowledge-base/ingest", response_model=dict)
async def trigger_ingestion(
    request: IngestRequest = IngestRequest(),
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Rebuild or update ChromaDB vector embeddings from all database scheme records."""
    schemes = await get_all_schemes_from_db(db, active_only=True)
    if request.scheme_ids:
        schemes = [s for s in schemes if s["id"] in request.scheme_ids]
    result = await ingest_schemes(schemes=schemes, force_rebuild=request.force_rebuild)
    return result


@router.post("/knowledge-base/query", response_model=dict)
async def query_knowledge_base(
    req: RagQueryRequest,
    user: User = Depends(verify_admin),
):
    """Run metadata-filtered semantic retrieval and return an evidence-backed response."""
    chunks = retrieve_scheme_evidence(
        query=req.query,
        state=req.state,
        category=req.category,
        jurisdiction=req.jurisdiction,
        top_k=req.top_k,
    )
    answer_payload = generate_evidence_backed_answer(
        query=req.query,
        retrieved_chunks=chunks,
        language=req.language,
    )
    return {
        "query": req.query,
        "filters": {"state": req.state, "category": req.category, "jurisdiction": req.jurisdiction},
        "retrieved_chunks": chunks,
        **answer_payload,
    }


@router.get("/knowledge-base/status", response_model=dict)
async def knowledge_base_status(
    user: User = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get vector collection index statistics and DB freshness overview."""
    schemes = await get_all_schemes_from_db(db, active_only=True)
    stale_schemes = [s["id"] for s in schemes if not s.get("is_fresh", False)]
    return {
        **get_collection_status(),
        "database_schemes": len(schemes),
        "stale_scheme_count": len(stale_schemes),
        "stale_scheme_ids": stale_schemes,
    }
