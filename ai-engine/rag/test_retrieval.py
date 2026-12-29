
"""
GramSetu - Retrieval Module Tests

Tests:
1. Normal retrieval
2. Top-K result limiting
3. Similarity threshold filtering
4. Empty query validation
5. Invalid parameter handling
"""

import sys
import unittest
from pathlib import Path

# --------------------------------------------------
# IMPORT CONFIGURATION
# --------------------------------------------------

RAG_DIRECTORY = Path(__file__).resolve().parent

sys.path.insert(0, str(RAG_DIRECTORY))

from embeddings import HashingEmbeddingProvider, EmbeddingService
from vector_store import VectorStore
from retrieval import Retriever


# --------------------------------------------------
# TEST CONFIGURATION
# --------------------------------------------------

TEST_DATABASE = RAG_DIRECTORY.parent / "persistence_test_db"

COLLECTION_NAME = "gramsetu_persistence_test"

DOCUMENT_ID = "retrieval_test_document"


# --------------------------------------------------
# TEST CLASS
# --------------------------------------------------

class TestRetriever(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        print("\nInitializing retrieval test environment...")

        # Initialize embedding service
        provider = HashingEmbeddingProvider(dimension=384)
        embedding_service = EmbeddingService(provider)

        # Initialize SQLite vector store
        cls.vector_store = VectorStore(
            embedding_service=embedding_service,
            collection_name=COLLECTION_NAME,
            persist_directory=TEST_DATABASE
        )

        # Initialize retriever
        cls.retriever = Retriever(cls.vector_store)

        # Prepare sample document chunks
        cls.sample_chunks = [
            {
                "chunk_id": 0,
                "text": (
                    "Government schemes provide financial "
                    "assistance to farmers."
                ),
                "start_char": 0,
                "end_char": 60,
                "metadata": {"category": "agriculture"}
            },
            {
                "chunk_id": 1,
                "text": (
                    "Students can apply for government "
                    "scholarships to support their education."
                ),
                "start_char": 61,
                "end_char": 137,
                "metadata": {"category": "education"}
            }
        ]

        # Prepare a clean test document
        cls.vector_store.delete_document(DOCUMENT_ID)

        # Insert sample chunks
        cls.vector_store.add_chunks(
            document_id=DOCUMENT_ID,
            file_name="RetrievalTest.txt",
            chunks=cls.sample_chunks
        )

        print("Test environment ready.")

    # --------------------------------------------------
    # TEST 1: NORMAL RETRIEVAL
    # --------------------------------------------------

    def test_normal_retrieval(self):

        results = self.retriever.retrieve(
            query="Government schemes provide financial assistance to farmers."
        )

        self.assertGreater(len(results), 0)

        self.assertIn("text", results[0])
        self.assertIn("similarity", results[0])
        self.assertIn("distance", results[0])
        self.assertIn("metadata", results[0])

        print("\nPASS: Normal retrieval")

    # --------------------------------------------------
    # TEST 2: TOP-K RESULT LIMITING
    # --------------------------------------------------

    def test_top_k_limiting(self):

        results = self.retriever.retrieve(
            query="Government schemes for farmers",
            top_k=1
        )

        self.assertEqual(len(results), 1)

        print("PASS: Top-K result limiting")

    # --------------------------------------------------
    # TEST 3: SIMILARITY THRESHOLD FILTERING
    # --------------------------------------------------

    def test_similarity_threshold(self):

        results = self.retriever.retrieve_with_threshold(
            query="Government schemes provide financial assistance to farmers.",
            top_k=5,
            min_similarity=0.99
        )

        # Every returned result must meet the threshold
        for result in results:
            self.assertGreaterEqual(
                result["similarity"],
                0.99
            )

        # Exact matching text should have similarity near 1
        self.assertGreater(len(results), 0)

        print("PASS: Similarity threshold filtering")

    # --------------------------------------------------
    # TEST 4: EMPTY QUERY VALIDATION
    # --------------------------------------------------

    def test_empty_query(self):

        invalid_queries = [
            "",
            "   "
        ]

        for query in invalid_queries:

            with self.subTest(query=query):

                with self.assertRaises(ValueError):
                    self.retriever.retrieve(query)

        print("PASS: Empty query validation")

    # --------------------------------------------------
    # TEST 5: INVALID PARAMETER HANDLING
    # --------------------------------------------------

    def test_invalid_parameters(self):

        # Invalid top_k values
        with self.assertRaises(ValueError):
            self.retriever.retrieve(
                "Government schemes",
                top_k=0
            )

        with self.assertRaises(TypeError):
            self.retriever.retrieve(
                "Government schemes",
                top_k="five"
            )

        # Invalid similarity thresholds
        with self.assertRaises(ValueError):
            self.retriever.retrieve_with_threshold(
                "Government schemes",
                min_similarity=1.5
            )

        with self.assertRaises(TypeError):
            self.retriever.retrieve_with_threshold(
                "Government schemes",
                min_similarity="high"
            )

        print("PASS: Invalid parameter handling")


# --------------------------------------------------
# RUN TESTS
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU RETRIEVAL MODULE TESTS")
    print("=" * 40)

    unittest.main(verbosity=2)