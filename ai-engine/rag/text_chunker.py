"""
GramSetu AI - RAG Text Chunker

Splits cleaned text into overlapping chunks suitable for semantic/keyword retrieval.
Preserves chunk index and source metadata.
"""

from typing import Any, Dict, List


def chunk_text(
    text: str,
    chunk_size: int = 700,
    chunk_overlap: int = 120,
    metadata: Dict[str, Any] | None = None,
) -> List[Dict[str, Any]]:
    """Split text into overlapping chunks respecting paragraph/word boundaries."""
    if not isinstance(text, str) or not text.strip():
        return []

    chunk_size = max(100, int(chunk_size))
    chunk_overlap = max(0, min(int(chunk_overlap), chunk_size // 2))
    base_meta = dict(metadata or {})

    normalized = text.strip()
    if len(normalized) <= chunk_size:
        return [{
            "chunk_index": 0,
            "text": normalized,
            "metadata": {**base_meta, "chunk_index": 0, "char_count": len(normalized)},
        }]

    chunks: List[Dict[str, Any]] = []
    start = 0
    total_len = len(normalized)

    while start < total_len:
        end = min(total_len, start + chunk_size)

        if end < total_len:
            # Prefer breaking on paragraph or sentence or space boundary
            split_at = normalized.rfind("\n\n", start + chunk_size // 2, end)
            if split_at == -1:
                split_at = normalized.rfind("\n", start + chunk_size // 2, end)
            if split_at == -1:
                split_at = normalized.rfind(" ", start + chunk_size // 2, end)
            if split_at > start:
                end = split_at

        piece = normalized[start:end].strip()
        if piece:
            idx = len(chunks)
            chunks.append({
                "chunk_index": idx,
                "text": piece,
                "metadata": {**base_meta, "chunk_index": idx, "char_count": len(piece)},
            })

        if end >= total_len:
            break

        next_start = end - chunk_overlap
        start = next_start if next_start > start else end

    return chunks
