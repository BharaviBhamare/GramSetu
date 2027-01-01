"""
GramSetu AI - RAG Retrieval Module

Indexes documents/scheme records into the single VectorStore and retrieves
only relevant chunks within permitted namespaces (preventing cross-user leaks
and unrelated context injection).
"""

from pathlib import Path
from typing import Any, Dict, List, Optional

from .text_chunker import chunk_text
from .text_extractor import clean_text, extract_text_from_file
from .vector_store import vector_store


def index_document_file(
    file_path: str | Path,
    doc_id: str,
    namespace: str = "public",
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Ingest PDF/DOCX/TXT document into the vector store."""
    extracted = extract_text_from_file(file_path)
    if not extracted.get("success"):
        return {
            "success": False,
            "doc_id": doc_id,
            "chunks_indexed": 0,
            "error": extracted.get("error", "Text extraction failed."),
        }

    meta = {
        "source_title": extracted["file_name"],
        "file_type": extracted["file_type"],
        "source_type": "document",
        **(extra_metadata or {}),
    }
    chunks = chunk_text(extracted["text"], metadata=meta)
    count = vector_store.upsert_chunks(doc_id=doc_id, chunks=chunks, namespace=namespace)
    return {
        "success": count > 0,
        "doc_id": doc_id,
        "namespace": namespace,
        "chunks_indexed": count,
        "file_name": extracted["file_name"],
        "character_count": extracted["character_count"],
    }


def index_raw_text(
    doc_id: str,
    text: str,
    source_title: str,
    namespace: str = "public",
    source_url: Optional[str] = None,
    source_type: str = "scheme",
    extra_metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Index cleaned raw text (e.g. OCR output or verified scheme record)."""
    cleaned = clean_text(text)
    if not cleaned:
        return {
            "success": False,
            "doc_id": doc_id,
            "chunks_indexed": 0,
            "error": "No readable text provided for indexing.",
        }

    meta: Dict[str, Any] = {
        "source_title": source_title,
        "source_type": source_type,
        **(extra_metadata or {}),
    }
    if source_url:
        meta["source_url"] = source_url

    chunks = chunk_text(cleaned, metadata=meta)
    count = vector_store.upsert_chunks(doc_id=doc_id, chunks=chunks, namespace=namespace)
    return {
        "success": count > 0,
        "doc_id": doc_id,
        "namespace": namespace,
        "chunks_indexed": count,
    }


def retrieve_relevant_chunks(
    query: str,
    user_id: Optional[str] = None,
    include_public: bool = True,
    top_k: int = 5,
    min_score: float = 0.2,
) -> Dict[str, Any]:
    """Retrieve relevant chunks scoped strictly to public + the requesting user's namespace."""
    if not isinstance(query, str) or not query.strip():
        return {"success": False, "chunks": [], "error": "Query cannot be empty."}

    namespaces: List[str] = []
    if include_public:
        namespaces.append("public")
    if user_id:
        namespaces.append(f"user:{user_id}")

    try:
        hits = vector_store.search(
            query=query.strip(),
            namespaces=namespaces,
            top_k=top_k,
            min_score=min_score,
        )
        return {
            "success": True,
            "chunks": hits,
            "total_found": len(hits),
            "namespaces": namespaces,
            "vector_backend": vector_store.backend,
        }
    except Exception as exc:
        return {
            "success": False,
            "chunks": [],
            "total_found": 0,
            "error": f"Retrieval failed: {exc}",
        }
