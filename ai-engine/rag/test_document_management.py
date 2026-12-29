"""
GramSetu - Document Management Tests

Tests:
1. Initial document ingestion.
2. Re-ingestion with fewer chunks.
3. Re-ingestion with more chunks.
4. Preservation of other documents.
5. Actual SQLite transaction rollback after insertion failure.
6. Empty chunk validation.
"""

import sqlite3
import tempfile
import unittest

from embeddings import (
    EmbeddingService,
    HashingEmbeddingProvider
)

from vector_store import VectorStore


class TestDocumentManagement(unittest.TestCase):

    def setUp(self):
        # Create a temporary directory for each test.
        self.temp_directory = tempfile.TemporaryDirectory()

        # Use hashing embeddings for local testing.
        provider = HashingEmbeddingProvider(dimension=384)
        embedding_service = EmbeddingService(provider)

        # Initialize SQLite vector store.
        self.store = VectorStore(
            embedding_service=embedding_service,
            collection_name="document_management_tests",
            persist_directory=self.temp_directory.name
        )

        self.document_id = "document_001"

        self.original_chunks = [
            {"chunk_id": 0, "text": "Original document chunk one."},
            {"chunk_id": 1, "text": "Original document chunk two."},
            {"chunk_id": 2, "text": "Original document chunk three."},
            {"chunk_id": 3, "text": "Original document chunk four."},
            {"chunk_id": 4, "text": "Original document chunk five."}
        ]

    def tearDown(self):
        # Remove temporary test database.
        self.temp_directory.cleanup()

    # --------------------------------------------------
    # TEST 1: INITIAL DOCUMENT INGESTION
    # --------------------------------------------------

    def test_initial_ingestion(self):

        inserted = self.store.add_chunks(
            self.document_id,
            "Original.txt",
            self.original_chunks
        )

        self.assertEqual(inserted, 5)
        self.assertEqual(self.store.count(), 5)

        print("PASS: Initial document ingestion")

    # --------------------------------------------------
    # TEST 2: RE-INGESTION WITH FEWER CHUNKS
    # --------------------------------------------------

    def test_reingestion_with_fewer_chunks(self):

        # Insert the original document.
        self.store.add_chunks(
            self.document_id,
            "Original.txt",
            self.original_chunks
        )

        # Re-ingest with fewer chunks.
        updated_chunks = [
            {"chunk_id": 0, "text": "Updated document chunk one."},
            {"chunk_id": 1, "text": "Updated document chunk two."}
        ]

        inserted = self.store.add_chunks(
            self.document_id,
            "Updated.txt",
            updated_chunks
        )

        self.assertEqual(inserted, 2)
        self.assertEqual(self.store.count(), 2)

        stored_chunks = self.store.get_all_chunks()

        self.assertEqual(len(stored_chunks), 2)

        for chunk in stored_chunks:
            self.assertEqual(
                chunk["metadata"]["file_name"],
                "Updated.txt"
            )

        print("PASS: Re-ingestion with fewer chunks")

    # --------------------------------------------------
    # TEST 3: RE-INGESTION WITH MORE CHUNKS
    # --------------------------------------------------

    def test_reingestion_with_more_chunks(self):

        # Initially insert two chunks.
        self.store.add_chunks(
            self.document_id,
            "Original.txt",
            self.original_chunks[:2]
        )

        # Re-ingest with seven chunks.
        updated_chunks = [
            {
                "chunk_id": index,
                "text": f"Expanded document chunk {index}."
            }
            for index in range(7)
        ]

        inserted = self.store.add_chunks(
            self.document_id,
            "Expanded.txt",
            updated_chunks
        )

        self.assertEqual(inserted, 7)
        self.assertEqual(self.store.count(), 7)

        print("PASS: Re-ingestion with more chunks")

    # --------------------------------------------------
    # TEST 4: PRESERVE OTHER DOCUMENTS
    # --------------------------------------------------

    def test_other_documents_remain_unchanged(self):

        # Insert two separate documents.
        self.store.add_chunks(
            "document_001",
            "First.txt",
            self.original_chunks[:3]
        )

        self.store.add_chunks(
            "document_002",
            "Second.txt",
            self.original_chunks[:2]
        )

        # Update only the first document.
        updated_chunks = [
            {
                "chunk_id": 0,
                "text": "Updated first document."
            }
        ]

        self.store.add_chunks(
            "document_001",
            "First.txt",
            updated_chunks
        )

        stored_chunks = self.store.get_all_chunks()

        first_document_chunks = [
            chunk for chunk in stored_chunks
            if chunk["metadata"]["document_id"] == "document_001"
        ]

        second_document_chunks = [
            chunk for chunk in stored_chunks
            if chunk["metadata"]["document_id"] == "document_002"
        ]

        self.assertEqual(len(first_document_chunks), 1)
        self.assertEqual(len(second_document_chunks), 2)
        self.assertEqual(self.store.count(), 3)

        print("PASS: Other documents remain unchanged")

    # --------------------------------------------------
    # TEST 5: ACTUAL DATABASE TRANSACTION ROLLBACK
    # --------------------------------------------------

    def test_rollback_after_failed_insertion(self):

        # Step 1: Insert the original document.
        self.store.add_chunks(
            self.document_id,
            "Original.txt",
            self.original_chunks
        )

        original_chunks = self.store.get_all_chunks()

        # Step 2: Create a SQLite trigger that deliberately
        # fails when updated document chunks are inserted.
        connection = sqlite3.connect(self.store.database_path)

        try:
            connection.execute("""
                CREATE TRIGGER fail_document_insert
                BEFORE INSERT ON document_chunks
                WHEN NEW.collection_name = 'document_management_tests'
                     AND NEW.document_id = 'document_001'
                BEGIN
                    SELECT RAISE(
                        ABORT,
                        'Simulated insertion failure'
                    );
                END;
            """)

            connection.commit()

        finally:
            connection.close()

        # Step 3: Prepare valid updated chunks.
        updated_chunks = [
            {
                "chunk_id": 0,
                "text": "Updated chunk one."
            },
            {
                "chunk_id": 1,
                "text": "Updated chunk two."
            }
        ]

        # Step 4: Attempt replacement.
        # The trigger causes SQLite insertion to fail.
        # The vector store should roll back the transaction.
        with self.assertRaises(sqlite3.IntegrityError):

            self.store.add_chunks(
                self.document_id,
                "Updated.txt",
                updated_chunks
            )

        # Step 5: Verify that the original chunks still exist.
        stored_chunks = self.store.get_all_chunks()

        self.assertEqual(len(stored_chunks), 5)
        self.assertEqual(self.store.count(), 5)

        # Verify original text and filenames are preserved.
        for old_chunk, new_chunk in zip(
            original_chunks,
            stored_chunks
        ):

            self.assertEqual(
                old_chunk["text"],
                new_chunk["text"]
            )

            self.assertEqual(
                old_chunk["metadata"]["file_name"],
                new_chunk["metadata"]["file_name"]
            )

        print(
            "PASS: Database transaction rollback preserves previous data"
        )

    # --------------------------------------------------
    # TEST 6: REJECT EMPTY CHUNK LIST
    # --------------------------------------------------

    def test_empty_chunks_rejected(self):

        with self.assertRaises(ValueError):

            self.store.add_chunks(
                self.document_id,
                "Empty.txt",
                []
            )

        self.assertEqual(self.store.count(), 0)

        print("PASS: Empty chunk validation")


# --------------------------------------------------
# RUN TESTS
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU DOCUMENT MANAGEMENT TESTS")
    print("=" * 50)

    unittest.main(verbosity=2)