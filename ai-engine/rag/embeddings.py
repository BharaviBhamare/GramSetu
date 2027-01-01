"""
GramSetu AI - RAG Embeddings Module

Uses sentence-transformers when installed (configurable via RAG_EMBEDDING_MODEL).
Provides a deterministic hashed token-vector fallback (clearly marked as lexical)
when sentence-transformers is not installed on the current host.
"""

from collections import Counter
import hashlib
import math
import os
import re
from typing import Dict, List, Tuple


DEFAULT_MODEL = os.getenv(
    "RAG_EMBEDDING_MODEL",
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
)
FALLBACK_DIM = 256

_WORD_RE = re.compile(r"[a-zA-Z0-9\u0900-\u097F]+")


def tokenize(text: str) -> List[str]:
    if not isinstance(text, str):
        return []
    return [tok.casefold() for tok in _WORD_RE.findall(text) if len(tok) > 1]


def _lexical_vector(text: str, dim: int = FALLBACK_DIM) -> List[float]:
    tokens = tokenize(text)
    if not tokens:
        return [0.0] * dim
    counts = Counter(tokens)
    vec = [0.0] * dim
    for token, count in counts.items():
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        bucket = int.from_bytes(digest[:4], "little") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[bucket] += sign * (1.0 + math.log(count))
    norm = math.sqrt(sum(v * v for v in vec))
    if norm > 0:
        vec = [v / norm for v in vec]
    return vec


class EmbeddingService:
    """Lazy-loading embedding provider supporting dense and lexical backends."""

    def __init__(self, model_name: str = DEFAULT_MODEL):
        self.model_name = model_name
        self._model = None
        self._backend: str | None = None
        self._load_error: str | None = None

    def _try_load_dense_model(self) -> bool:
        if os.getenv("RAG_USE_LEXICAL_ONLY", "").lower() in ("1", "true", "yes"):
            self._backend = "lexical_hash"
            return False
        if self._backend == "sentence_transformers" and self._model is not None:
            return True
        if self._backend == "lexical_hash":
            return False
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore

            self._model = SentenceTransformer(self.model_name)
            self._backend = "sentence_transformers"
            self._load_error = None
            return True
        except Exception as exc:
            self._model = None
            self._backend = "lexical_hash"
            self._load_error = str(exc)
            return False

    @property
    def backend_name(self) -> str:
        if self._backend is None:
            self._try_load_dense_model()
        return self._backend or "lexical_hash"

    def embed_texts(self, texts: List[str]) -> Tuple[List[List[float]], str]:
        if not texts:
            return [], self.backend_name
        if self._try_load_dense_model() and self._model is not None:
            vectors = self._model.encode(texts, normalize_embeddings=True)
            return [vec.tolist() for vec in vectors], "sentence_transformers"
        return [_lexical_vector(t) for t in texts], "lexical_hash"

    def embed_query(self, query: str) -> Tuple[List[float], str]:
        vectors, backend = self.embed_texts([query])
        return (vectors[0] if vectors else [0.0] * FALLBACK_DIM), backend

    def status(self) -> Dict[str, object]:
        return {
            "model_name": self.model_name,
            "backend": self._backend or "uninitialized",
            "dense_available": self._backend == "sentence_transformers",
            "fallback_reason": self._load_error,
        }


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return float(dot / (norm_a * norm_b))


embedding_service = EmbeddingService()
