"""GramSetu AI - RAG Pipeline Public Interface."""

from .context_builder import build_context
from .document_loader import SUPPORTED_FORMATS, load_document
from .embeddings import embedding_service
from .response_generator import generate_grounded_response
from .retrieval import (
    index_document_file,
    index_raw_text,
    retrieve_relevant_chunks,
)
from .source_citations import build_citations
from .text_chunker import chunk_text
from .text_extractor import clean_text, extract_text_from_file
from .vector_store import vector_store


def run_rag_query(
    query: str,
    user_id: str | None = None,
    language: str = "en",
    top_k: int = 5,
    min_score: float = 0.2,
    user_context_summary: str | None = None,
):
    """Execute retrieve -> build_context -> generate_grounded_response."""
    retrieval = retrieve_relevant_chunks(
        query=query,
        user_id=user_id,
        include_public=True,
        top_k=top_k,
        min_score=min_score,
    )
    if not retrieval.get("success"):
        return {
            "success": False,
            "grounded": False,
            "citations": [],
            "error": retrieval.get("error", "RAG retrieval failed."),
        }

    ctx = build_context(retrieval.get("chunks", []))
    result = generate_grounded_response(
        query=query,
        context_text=ctx["context_text"],
        citations=ctx["citations"],
        language=language,
        user_context_summary=user_context_summary,
    )
    result["chunks_used"] = ctx["chunks_used"]
    result["vector_backend"] = retrieval.get("vector_backend")
    return result


__all__ = [
    "SUPPORTED_FORMATS",
    "load_document",
    "clean_text",
    "extract_text_from_file",
    "chunk_text",
    "embedding_service",
    "vector_store",
    "index_document_file",
    "index_raw_text",
    "retrieve_relevant_chunks",
    "build_citations",
    "build_context",
    "generate_grounded_response",
    "run_rag_query",
]
