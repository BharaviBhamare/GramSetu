"""
GramSetu AI - RAG Vector Store

Single persistent vector store for GramSetu:
- Uses ChromaDB when installed.
- Falls back cleanly to a single persistent JSON index (with exact namespace
  filtering and cosine similarity + lexical overlap) when ChromaDB is absent.
- Isolates documents strictly by namespace ('public' vs 'user:<user_id>').
"""

import json
import os
from pathlib import Path
from threading import RLock
from typing import Any, Dict, List, Optional

from .embeddings import cosine_similarity, embedding_service, tokenize


DEFAULT_STORE_DIR = Path(
    os.getenv(
        "RAG_STORE_DIR",
        str(Path(__file__).resolve().parents[2] / "data" / "rag_store"),
    )
)


class VectorStore:
    """Single thread-safe persistent vector store."""

    def __init__(self, store_dir: Path = DEFAULT_STORE_DIR):
        self.store_dir = Path(store_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._chroma_collection = None
        self._backend: Optional[str] = None
        self._json_path = self.store_dir / "index.json"
        self._records: List[Dict[str, Any]] = []
        self._init_backend()

    def _init_backend(self) -> None:
        if os.getenv("RAG_USE_JSON_STORE", "").lower() in ("1", "true", "yes"):
            self._backend = "json_local"
            self._load_json()
            return
        try:
            import chromadb  # type: ignore

            client = chromadb.PersistentClient(path=str(self.store_dir / "chroma"))
            self._chroma_collection = client.get_or_create_collection(
                name="gramsetu_documents",
                metadata={"hnsw:space": "cosine"},
            )
            self._backend = "chromadb"
        except Exception:
            self._backend = "json_local"
            self._load_json()

    def _load_json(self) -> None:
        if self._json_path.exists():
            try:
                data = json.loads(self._json_path.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    self._records = data
                    return
            except Exception:
                pass
        self._records = []

    def _save_json(self) -> None:
        tmp = self._json_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._records, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self._json_path)

    @property
    def backend(self) -> str:
        return self._backend or "json_local"

    def upsert_chunks(
        self,
        doc_id: str,
        chunks: List[Dict[str, Any]],
        namespace: str = "public",
    ) -> int:
        """Replace all indexed chunks for (namespace, doc_id) to prevent duplicates."""
        if not doc_id or not chunks:
            return 0

        texts = [c["text"] for c in chunks if isinstance(c.get("text"), str) and c["text"].strip()]
        if not texts:
            return 0

        vectors, embed_backend = embedding_service.embed_texts(texts)

        ids = [f"{namespace}::{doc_id}::{i}" for i in range(len(texts))]
        metadatas = []
        for i, chunk in enumerate(chunks[: len(texts)]):
            raw_meta = dict(chunk.get("metadata") or {})
            raw_meta["doc_id"] = str(doc_id)
            raw_meta["namespace"] = str(namespace)
            raw_meta["chunk_index"] = i
            raw_meta["embed_backend"] = embed_backend
            # Ensure Chroma-compatible primitive metadata values
            clean_meta: Dict[str, Any] = {}
            for k, v in raw_meta.items():
                if isinstance(v, (str, int, float, bool)):
                    clean_meta[k] = v
                elif v is not None:
                    clean_meta[k] = str(v)
            metadatas.append(clean_meta)

        with self._lock:
            if self._backend == "chromadb" and self._chroma_collection is not None:
                try:
                    self._chroma_collection.delete(
                        where={"$and": [{"doc_id": str(doc_id)}, {"namespace": str(namespace)}]}
                    )
                except Exception:
                    pass
                self._chroma_collection.upsert(
                    ids=ids,
                    embeddings=vectors,
                    documents=texts,
                    metadatas=metadatas,
                )
                return len(texts)

            # Remove previous records for same (namespace, doc_id)
            self._records = [
                r for r in self._records
                if not (
                    r.get("metadata", {}).get("doc_id") == str(doc_id)
                    and r.get("metadata", {}).get("namespace") == str(namespace)
                )
            ]
            for cid, text, vec, meta in zip(ids, texts, vectors, metadatas):
                self._records.append({
                    "id": cid,
                    "text": text,
                    "embedding": vec,
                    "metadata": meta,
                })
            self._save_json()
            return len(texts)

    def delete_document(self, doc_id: str, namespace: str = "public") -> int:
        with self._lock:
            if self._backend == "chromadb" and self._chroma_collection is not None:
                try:
                    self._chroma_collection.delete(
                        where={"$and": [{"doc_id": str(doc_id)}, {"namespace": str(namespace)}]}
                    )
                    return 1
                except Exception:
                    return 0
            before = len(self._records)
            self._records = [
                r for r in self._records
                if not (
                    r.get("metadata", {}).get("doc_id") == str(doc_id)
                    and r.get("metadata", {}).get("namespace") == str(namespace)
                )
            ]
            removed = before - len(self._records)
            if removed:
                self._save_json()
            return removed

    def search(
        self,
        query: str,
        namespaces: List[str],
        top_k: int = 5,
        min_score: float = 0.15,
    ) -> List[Dict[str, Any]]:
        if not query or not query.strip() or not namespaces:
            return []

        query_vec, query_backend = embedding_service.embed_query(query)
        query_tokens = set(tokenize(query))

        with self._lock:
            if self._backend == "chromadb" and self._chroma_collection is not None:
                where_filter: Dict[str, Any] = (
                    {"namespace": namespaces[0]}
                    if len(namespaces) == 1
                    else {"namespace": {"$in": namespaces}}
                )
                try:
                    res = self._chroma_collection.query(
                        query_embeddings=[query_vec],
                        n_results=max(1, int(top_k)),
                        where=where_filter,
                    )
                    docs = (res.get("documents") or [[]])[0]
                    metas = (res.get("metadatas") or [[]])[0]
                    dists = (res.get("distances") or [[]])[0]
                    hits = []
                    for doc_text, meta, dist in zip(docs, metas, dists):
                        score = max(0.0, 1.0 - float(dist))
                        if score >= min_score:
                            hits.append({
                                "text": doc_text,
                                "metadata": meta or {},
                                "score": round(score, 4),
                            })
                    return hits
                except Exception:
                    return []

            allowed = set(namespaces)
            scored: List[Dict[str, Any]] = []
            for record in self._records:
                meta = record.get("metadata") or {}
                if meta.get("namespace") not in allowed:
                    continue

                text = record.get("text", "")
                vec = record.get("embedding") or []
                vec_score = (
                    cosine_similarity(query_vec, vec)
                    if meta.get("embed_backend") == query_backend
                    else 0.0
                )

                # Keyword overlap boost helps short Marathi/Hindi/English queries
                doc_tokens = set(tokenize(text))
                overlap = (
                    len(query_tokens & doc_tokens) / max(1, len(query_tokens))
                    if query_tokens
                    else 0.0
                )
                combined = max(vec_score, overlap * 0.85, 0.55 * vec_score + 0.45 * overlap)

                if combined >= min_score:
                    scored.append({
                        "text": text,
                        "metadata": meta,
                        "score": round(float(combined), 4),
                    })

            scored.sort(key=lambda item: item["score"], reverse=True)
            return scored[: max(1, int(top_k))]

    def status(self) -> Dict[str, Any]:
        with self._lock:
            count = len(self._records)
            if self._backend == "chromadb" and self._chroma_collection is not None:
                try:
                    count = self._chroma_collection.count()
                except Exception:
                    count = -1
            return {
                "backend": self.backend,
                "store_dir": str(self.store_dir),
                "total_chunks": count,
                "embeddings": embedding_service.status(),
            }


vector_store = VectorStore()
