"""
GramSetu AI - RAG Source Citations Module

Formats structured, deduplicated citations from retrieved chunks.
"""

from typing import Any, Dict, List


def build_citations(chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    citations: List[Dict[str, Any]] = []

    for chunk in chunks:
        meta = chunk.get("metadata") or {}
        doc_id = str(meta.get("doc_id") or "")
        title = str(meta.get("source_title") or "Source document")
        url = meta.get("source_url")
        key = (doc_id, title, url)
        if key in seen:
            continue
        seen.add(key)

        citations.append({
            "citation_id": len(citations) + 1,
            "doc_id": doc_id,
            "title": title,
            "source_type": meta.get("source_type", "document"),
            "source_url": url,
            "verification_status": meta.get("verification_status"),
            "score": chunk.get("score", 0.0),
        })

    return citations
