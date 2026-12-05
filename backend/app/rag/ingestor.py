"""
AGSIS - RAG Ingestion Pipeline
Official-source ingestion, PDF/webpage extraction, text cleaning,
metadata extraction, LangChain chunking, and ChromaDB vector indexing.
"""
import logging
import json
import re
from html.parser import HTMLParser
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings
from app.services.scheme_seed import SEED_SCHEMES
from app.agents.verification import _is_official_source

logger = logging.getLogger("agsis.rag.ingestor")


class _HTMLTextExtractor(HTMLParser):
    """Lightweight HTML-to-text extractor skipping script/style/nav boilerplate."""

    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self._skip_tags = {"script", "style", "noscript", "svg", "nav", "footer"}
        self._chunks: List[str] = []
        self.title: str = ""
        self._in_title = False

    def handle_starttag(self, tag: str, attrs):
        t = tag.lower()
        if t in self._skip_tags:
            self._skip_depth += 1
        if t == "title":
            self._in_title = True

    def handle_endtag(self, tag: str):
        t = tag.lower()
        if t in self._skip_tags and self._skip_depth > 0:
            self._skip_depth -= 1
        if t == "title":
            self._in_title = False
        if t in {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "br"}:
            self._chunks.append("\n")

    def handle_data(self, data: str):
        if self._in_title and not self.title:
            self.title = data.strip()
        if self._skip_depth == 0:
            stripped = data.strip()
            if stripped:
                self._chunks.append(stripped + " ")

    def get_text(self) -> str:
        return "".join(self._chunks)


def clean_text(raw_text: str) -> str:
    """Clean extracted text by removing control characters and normalizing whitespace."""
    if not raw_text:
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", raw_text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> Dict[str, Any]:
    """Extract and clean text from an official scheme PDF using PyMuPDF."""
    import fitz  # PyMuPDF

    pages_text: List[str] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
        page_count = len(doc)
        doc_metadata = doc.metadata or {}
        for page in doc:
            page_txt = page.get_text("text") or ""
            if page_txt.strip():
                pages_text.append(page_txt)

    cleaned = clean_text("\n\n".join(pages_text))
    return {
        "text": cleaned,
        "page_count": page_count,
        "title": doc_metadata.get("title") or "",
        "char_count": len(cleaned),
    }


async def extract_text_from_url(url: str) -> Dict[str, Any]:
    """
    Fetch an official webpage and extract cleaned text.
    Checks whether URL belongs to the official government domain allowlist.
    """
    import httpx

    is_official = _is_official_source(url)
    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        response = await client.get(url, headers={"User-Agent": "AGSIS-Bot/1.0"})
        response.raise_for_status()
        content_type = response.headers.get("content-type", "").lower()

        if "application/pdf" in content_type or url.lower().endswith(".pdf"):
            pdf_res = extract_text_from_pdf_bytes(response.content)
            return {
                "url": str(response.url),
                "is_official_domain": is_official,
                "content_type": "pdf",
                "title": pdf_res["title"] or url,
                "text": pdf_res["text"],
                "char_count": pdf_res["char_count"],
            }

        parser = _HTMLTextExtractor()
        parser.feed(response.text)
        cleaned = clean_text(parser.get_text())
        return {
            "url": str(response.url),
            "is_official_domain": is_official,
            "content_type": "html",
            "title": parser.title or url,
            "text": cleaned,
            "char_count": len(cleaned),
        }


def extract_scheme_metadata(text: str, source_url: str = "") -> Dict[str, Any]:
    """
    Extract candidate metadata signals from cleaned official text.
    Never invents deadlines or benefit amounts if not explicitly present.
    """
    income_matches = re.findall(r"(?:₹|Rs\.?|INR)\s*([0-9,]+(?:\.[0-9]+)?)", text, flags=re.IGNORECASE)
    portal_urls = list(dict.fromkeys(re.findall(r"https?://[^\s\)\],\"']+\.(?:gov\.in|nic\.in)[^\s\)\],\"']*", text)))
    return {
        "source_url": source_url,
        "is_official_domain": _is_official_source(source_url) if source_url else False,
        "detected_amounts_raw": income_matches[:5],
        "detected_official_urls": portal_urls[:5],
        "word_count": len(text.split()),
    }


def _get_chroma_client():
    """Get ChromaDB persistent client."""
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    return chromadb.PersistentClient(
        path=settings.chroma_path,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def _get_or_create_collection(client, reset: bool = False):
    """Get or create the scheme collection."""
    if reset:
        try:
            client.delete_collection(settings.CHROMA_COLLECTION_NAME)
            logger.info(f"Deleted existing collection '{settings.CHROMA_COLLECTION_NAME}'")
        except Exception:
            pass

    return client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION_NAME,
        metadata={"description": "AGSIS Government Scheme Knowledge Base"},
    )


def _prepare_scheme_documents(scheme: dict) -> List[dict]:
    """
    Convert a scheme record into section-specific searchable chunks with rich metadata.
    Uses LangChain RecursiveCharacterTextSplitter for long text sections.
    """
    chunks = []
    scheme_id = scheme["id"]
    last_verified = scheme.get("last_verified_date")
    last_verified_str = last_verified.isoformat() if isinstance(last_verified, datetime) else str(last_verified or "")

    base_metadata = {
        "scheme_id": scheme_id,
        "scheme_name": scheme["scheme_name"],
        "category": scheme.get("category", "other"),
        "jurisdiction": scheme.get("jurisdiction", "central"),
        "applicable_state": scheme.get("applicable_state") or "all",
        "department": scheme.get("department") or "",
        "source_url": scheme.get("official_source_url") or scheme.get("official_portal_url") or "",
        "source_title": scheme.get("source_title") or scheme["scheme_name"],
        "verification_status": scheme.get("verification_status", "PENDING"),
        "last_verified": last_verified_str,
    }

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    sections = []

    overview_text = clean_text(
        f"Scheme: {scheme['scheme_name']}\n"
        f"Department: {scheme.get('department', 'N/A')}\n"
        f"Category: {scheme.get('category', 'other')}\n"
        f"Jurisdiction: {scheme.get('jurisdiction', 'central')}\n"
        f"State: {scheme.get('applicable_state', 'all')}\n"
        f"Target Beneficiaries: {', '.join(scheme.get('target_beneficiaries') or [])}\n"
        f"Description: {scheme.get('description', 'N/A')}"
    )
    sections.append(("overview", overview_text))

    if scheme.get("eligibility_summary") or scheme.get("eligibility_rules"):
        eligibility_text = clean_text(
            f"Scheme: {scheme['scheme_name']}\n"
            f"Eligibility Criteria: {scheme.get('eligibility_summary', '')}\n"
            f"Structured Rules: {json.dumps(scheme.get('eligibility_rules') or {}, default=str)}"
        )
        sections.append(("eligibility", eligibility_text))

    if scheme.get("benefits"):
        amt = f"\nAmount: ₹{scheme['benefit_amount']:,.0f}" if scheme.get("benefit_amount") else ""
        benefits_text = clean_text(
            f"Scheme: {scheme['scheme_name']}\n"
            f"Benefits: {scheme['benefits']}{amt}"
        )
        sections.append(("benefits", benefits_text))

    docs = scheme.get("required_documents") or []
    if docs:
        doc_names = [d["name"] if isinstance(d, dict) else str(d) for d in docs]
        docs_text = clean_text(
            f"Scheme: {scheme['scheme_name']}\n"
            f"Required Documents: {', '.join(doc_names)}"
        )
        sections.append(("documents", docs_text))

    if scheme.get("application_procedure"):
        proc_text = clean_text(
            f"Scheme: {scheme['scheme_name']}\n"
            f"Official Portal: {scheme.get('official_portal_url', 'Not specified')}\n"
            f"Application Procedure:\n{scheme['application_procedure']}"
        )
        sections.append(("application", proc_text))

    for section_name, section_text in sections:
        split_texts = splitter.split_text(section_text)
        for idx, chunk_text in enumerate(split_texts):
            chunk_id = f"{scheme_id}_{section_name}_{idx}"
            chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "metadata": {**base_metadata, "section": section_name},
            })

    return chunks


async def ingest_official_document(
    scheme: dict,
    extracted_text: str,
    source_url: str,
    source_title: str,
    section_name: str = "official_document",
) -> dict:
    """Chunk and index an extracted official PDF or webpage into ChromaDB."""
    cleaned = clean_text(extracted_text)
    if not cleaned:
        return {"status": "empty", "chunks_indexed": 0}

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    parts = splitter.split_text(cleaned)

    now_iso = datetime.now(timezone.utc).isoformat()
    client = _get_chroma_client()
    collection = _get_or_create_collection(client, reset=False)

    ids = [f"{scheme['id']}_{section_name}_{i}" for i in range(len(parts))]
    metadatas = [
        {
            "scheme_id": scheme["id"],
            "scheme_name": scheme["scheme_name"],
            "category": scheme.get("category", "other"),
            "jurisdiction": scheme.get("jurisdiction", "central"),
            "applicable_state": scheme.get("applicable_state") or "all",
            "department": scheme.get("department") or "",
            "source_url": source_url,
            "source_title": source_title or scheme["scheme_name"],
            "verification_status": "VERIFIED" if _is_official_source(source_url) else "UNVERIFIED",
            "last_verified": now_iso,
            "section": section_name,
        }
        for _ in parts
    ]
    collection.upsert(ids=ids, documents=parts, metadatas=metadatas)

    return {
        "status": "indexed",
        "scheme_id": scheme["id"],
        "chunks_indexed": len(parts),
        "is_official_domain": _is_official_source(source_url),
        "extracted_metadata": extract_scheme_metadata(cleaned, source_url),
    }


def delete_scheme_vectors(scheme_id: str) -> None:
    """Remove all vector chunks belonging to a scheme_id from ChromaDB."""
    try:
        client = _get_chroma_client()
        collection = client.get_collection(settings.CHROMA_COLLECTION_NAME)
        collection.delete(where={"scheme_id": scheme_id})
    except Exception as e:
        logger.warning(f"[RAG] Could not delete vectors for {scheme_id}: {e}")


async def ingest_schemes(
    schemes: Optional[List[dict]] = None,
    force_rebuild: bool = False,
) -> dict:
    """
    Ingest scheme records into ChromaDB.
    Returns status report.
    """
    if schemes is None:
        schemes = SEED_SCHEMES

    errors = []
    indexed = 0
    total_chunks = 0

    try:
        client = _get_chroma_client()
        collection = _get_or_create_collection(client, reset=force_rebuild)

        for scheme in schemes:
            try:
                chunks = _prepare_scheme_documents(scheme)
                if not chunks:
                    continue
                collection.upsert(
                    ids=[c["id"] for c in chunks],
                    documents=[c["text"] for c in chunks],
                    metadatas=[c["metadata"] for c in chunks],
                )
                indexed += 1
                total_chunks += len(chunks)
                logger.info(f"[RAG] Indexed scheme: {scheme['id']} ({len(chunks)} chunks)")
            except Exception as e:
                error_msg = f"Failed to index scheme {scheme.get('id', '?')}: {str(e)}"
                logger.error(f"[RAG] {error_msg}")
                errors.append(error_msg)

        return {
            "status": "completed" if not errors else "completed_with_errors",
            "total_schemes": len(schemes),
            "indexed_schemes": indexed,
            "total_chunks": total_chunks,
            "errors": errors,
        }

    except Exception as e:
        logger.error(f"[RAG] Fatal ingestion error: {e}", exc_info=True)
        return {
            "status": "failed",
            "total_schemes": len(schemes),
            "indexed_schemes": indexed,
            "total_chunks": total_chunks,
            "errors": [str(e)],
        }


def get_collection_status() -> dict:
    """Get current vector database status."""
    try:
        client = _get_chroma_client()
        collection = client.get_collection(settings.CHROMA_COLLECTION_NAME)
        return {
            "status": "available",
            "collection_name": settings.CHROMA_COLLECTION_NAME,
            "document_count": collection.count(),
            "persist_directory": settings.chroma_path,
        }
    except Exception as e:
        return {
            "status": "unavailable",
            "error": str(e),
        }
