"""
GramSetu - Complete RAG Pipeline Integration Tests

Tests:
1. Document ingestion
2. Chunk storage
3. Document retrieval
4. Context construction
5. Response generation
6. Source citations
7. Document deletion
8. Input validation

Uses a mock LLM provider.
No real LLM API is required.
"""

import os
import tempfile
import unittest

from embeddings import (
    EmbeddingService,
    HashingEmbeddingProvider
)

from response_generator import LLMProvider

from rag_pipeline import RAGPipeline


# --------------------------------------------------
# MOCK LLM PROVIDER
# --------------------------------------------------

class MockLLMProvider(LLMProvider):
    """
    Mock LLM provider for integration testing.

    Returns a predefined response instead of
    connecting to an actual language model.
    """

    def generate(self, prompt: str) -> str:

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        return (
            "According to the available document, "
            "GramSetu helps citizens discover "
            "government schemes."
        )


# --------------------------------------------------
# RAG PIPELINE TESTS
# --------------------------------------------------

class TestRAGPipeline(unittest.TestCase):

    def setUp(self):
        """
        Prepare an isolated environment for each test.
        """

        self.temp_directory = tempfile.TemporaryDirectory()

        self.database_directory = os.path.join(
            self.temp_directory.name,
            "vector_db"
        )

        self.document_path = os.path.join(
            self.temp_directory.name,
            "sample_document.txt"
        )

        self.document_content = """
        GramSetu is an AI-powered platform designed
        to help citizens discover government schemes.

        The platform uses document intelligence
        and retrieval augmented generation to find
        relevant information from available documents.

        Citizens can ask questions and receive
        information based on the uploaded documents.
        """

        with open(
            self.document_path,
            "w",
            encoding="utf-8"
        ) as file:
            file.write(self.document_content)

        # Initialize embedding service.
        embedding_provider = HashingEmbeddingProvider(
            dimension=384
        )

        self.embedding_service = EmbeddingService(
            embedding_provider
        )

        # Initialize mock LLM.
        self.llm_provider = MockLLMProvider()

        # Initialize complete RAG pipeline.
        self.pipeline = RAGPipeline(
            embedding_service=self.embedding_service,
            llm_provider=self.llm_provider,
            collection_name="test_collection",
            persist_directory=self.database_directory,
            chunk_size=150,
            overlap=30,
            top_k=3,
            min_similarity=0.0,
            max_context_length=2000
        )

        self.document_id = "test_document_001"

    def tearDown(self):
        """
        Remove temporary files and database.
        """

        self.temp_directory.cleanup()

    # --------------------------------------------------
    # TEST 1: DOCUMENT INGESTION
    # --------------------------------------------------

    def test_document_ingestion(self):

        result = self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["document_id"],
            self.document_id
        )

        self.assertEqual(
            result["file_name"],
            "sample_document.txt"
        )

        self.assertGreater(
            result["chunk_count"],
            0
        )

        self.assertEqual(
            result["stored_chunks"],
            result["chunk_count"]
        )

        print("PASS: Document ingestion")

    # --------------------------------------------------
    # TEST 2: CHUNK STORAGE
    # --------------------------------------------------

    def test_chunk_storage(self):

        self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        stored_count = self.pipeline.get_document_count()

        self.assertGreater(
            stored_count,
            0
        )

        print("PASS: Chunk storage")

    # --------------------------------------------------
    # TEST 3: DOCUMENT RETRIEVAL
    # --------------------------------------------------

    def test_document_retrieval(self):

        self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        results = self.pipeline.retriever.retrieve(
            query="What is GramSetu?",
            top_k=3
        )

        self.assertIsInstance(results, list)

        self.assertGreater(
            len(results),
            0
        )

        self.assertIn(
            "text",
            results[0]
        )

        self.assertIn(
            "similarity",
            results[0]
        )

        print("PASS: Document retrieval")

    # --------------------------------------------------
    # TEST 4: CONTEXT CONSTRUCTION
    # --------------------------------------------------

    def test_context_construction(self):

        self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        retrieved_results = self.pipeline.retriever.retrieve(
            query="What is GramSetu?",
            top_k=3
        )

        context_data = self.pipeline.context_builder.build_context(
            retrieved_results
        )

        self.assertIsInstance(
            context_data["context"],
            str
        )

        self.assertGreater(
            len(context_data["context"]),
            0
        )

        self.assertGreater(
            context_data["context_length"],
            0
        )

        self.assertGreater(
            len(context_data["sources"]),
            0
        )

        print("PASS: Context construction")

    # --------------------------------------------------
    # TEST 5: RESPONSE GENERATION
    # --------------------------------------------------

    def test_response_generation(self):

        self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        result = self.pipeline.ask_question(
            "What is GramSetu?"
        )

        self.assertTrue(result["success"])

        self.assertIsInstance(
            result["answer"],
            str
        )

        self.assertGreater(
            len(result["answer"]),
            0
        )

        self.assertIn(
            "GramSetu",
            result["answer"]
        )

        print("PASS: Response generation")

    # --------------------------------------------------
    # TEST 6: SOURCE CITATIONS
    # --------------------------------------------------

    def test_source_citations(self):

        self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        result = self.pipeline.ask_question(
            "What is GramSetu?"
        )

        self.assertGreater(
            len(result["sources"]),
            0
        )

        self.assertEqual(
            result["sources"][0]["file_name"],
            "sample_document.txt"
        )

        self.assertIn(
            "Sources:",
            result["answer"]
        )

        print("PASS: Source citations")

    # --------------------------------------------------
    # TEST 7: DOCUMENT DELETION
    # --------------------------------------------------

    def test_document_deletion(self):

        self.pipeline.ingest_document(
            self.document_path,
            document_id=self.document_id
        )

        initial_count = self.pipeline.get_document_count()

        self.assertGreater(
            initial_count,
            0
        )

        deleted_count = self.pipeline.delete_document(
            self.document_id
        )

        self.assertEqual(
            deleted_count,
            initial_count
        )

        final_count = self.pipeline.get_document_count()

        self.assertEqual(
            final_count,
            0
        )

        print("PASS: Document deletion")

    # --------------------------------------------------
    # TEST 8: EMPTY QUESTION VALIDATION
    # --------------------------------------------------

    def test_empty_question(self):

        with self.assertRaises(ValueError):

            self.pipeline.ask_question("")

        print("PASS: Empty question validation")

    # --------------------------------------------------
    # TEST 9: NO DOCUMENTS AVAILABLE
    # --------------------------------------------------

    def test_no_documents_available(self):

        result = self.pipeline.ask_question(
            "What is GramSetu?"
        )

        self.assertFalse(
            result["success"]
        )

        self.assertEqual(
            result["sources"],
            []
        )

        self.assertEqual(
            result["retrieved_chunk_count"],
            0
        )

        print("PASS: No documents available")


# --------------------------------------------------
# RUN TESTS
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU RAG PIPELINE INTEGRATION TESTS")
    print("=" * 50)

    unittest.main(verbosity=2)