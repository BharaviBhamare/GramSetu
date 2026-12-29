"""
GramSetu - Document Retrieval Module

This module retrieves relevant document chunks
from the SQLite vector store based on a user query.
"""

from vector_store import VectorStore


class Retriever:
    """
    Retrieves relevant document chunks using
    embedding-based similarity search.
    """

    def __init__(self, vector_store: VectorStore):
        """
        Initialize the retriever.

        Args:
            vector_store: Initialized SQLite VectorStore.
        """

        if not isinstance(vector_store, VectorStore):
            raise TypeError(
                "vector_store must be an instance of VectorStore."
            )

        self.vector_store = vector_store

    # --------------------------------------------------
    # RETRIEVE DOCUMENTS
    # --------------------------------------------------

    def retrieve(self, query: str, top_k: int = 5):
        """
        Retrieve the most relevant document chunks.

        Args:
            query: User's question or search query.
            top_k: Maximum number of results.

        Returns:
            List of relevant document chunks.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty.")

        if not isinstance(top_k, int) or isinstance(top_k, bool):
            raise TypeError("top_k must be an integer.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        # Search the SQLite vector database
        results = self.vector_store.search(
            query=query.strip(),
            top_k=top_k
        )

        return results

    # --------------------------------------------------
    # RETRIEVE WITH SIMILARITY THRESHOLD
    # --------------------------------------------------

    def retrieve_with_threshold(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float = 0.3
    ):
        """
        Retrieve document chunks above a minimum
        similarity score.

        Args:
            query: User's question.
            top_k: Maximum number of results.
            min_similarity: Minimum cosine similarity.

        Returns:
            Filtered list of relevant document chunks.
        """

        if not isinstance(min_similarity, (int, float)):
            raise TypeError(
                "min_similarity must be a number."
            )

        if not 0 <= min_similarity <= 1:
            raise ValueError(
                "min_similarity must be between 0 and 1."
            )

        results = self.retrieve(
            query=query,
            top_k=top_k
        )

        filtered_results = [
            result
            for result in results
            if result["similarity"] >= min_similarity
        ]

        return filtered_results