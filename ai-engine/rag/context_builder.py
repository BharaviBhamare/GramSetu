"""
GramSetu AI - RAG Context Builder

Builds bounded, source-numbered context from retrieved chunks.
Never injects empty or unrelated text.
"""

from typing import Any, Dict, List

from .source_citations import build_citations


def build_context(
    chunks: List[Dict[str, Any]],
    max_chars: int = 3500,
) -> Dict[str, Any]:
    if not chunks:
        return {
            "has_context": False,
            "context_text": "",
            "citations": [],
            "chunks_used": 0,
        }

    citations = build_citations(chunks)
    citation_lookup = {
        c["doc_id"]: c["citation_id"]
        for c in citations
    }

    sections: List[str] = []
    used = 0
    total_chars = 0

    for chunk in chunks:
        text = str(chunk.get("text") or "").strip()
        if not text:
            continue
        meta = chunk.get("metadata") or {}
        cid = citation_lookup.get(str(meta.get("doc_id") or ""), used + 1)
        title = meta.get("source_title") or "Source"
        block = f"[{cid}] ({title}):\n{text}"
        if total_chars + len(block) > max_chars and sections:
            break
        sections.append(block)
        total_chars += len(block)
        used += 1

    return {
        "has_context": bool(sections),
        "context_text": "\n\n".join(sections),
        "citations": citations,
        "chunks_used": used,
    }
