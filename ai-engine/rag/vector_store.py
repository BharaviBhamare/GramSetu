
"""
GramSetu - SQLite Vector Store

This module provides persistent vector storage using SQLite.

Features:
1. SQLite database creation.
2. Embedding serialization and deserialization.
3. Document chunk insertion and replacement.
4. Embedding retrieval.
5. Cosine similarity calculation.
6. Similarity-based search.
7. Document deletion.
8. Local testing.

ChromaDB is not required.
"""

import json
import math
import sqlite3
import struct

from pathlib import Path


# --------------------------------------------------
# 1. VECTOR STORE
# --------------------------------------------------

class VectorStore:

    """
    SQLite-based vector storage for GramSetu.

    Stores document chunks, embeddings, and metadata.

    Embeddings are stored as binary BLOB values.
    """

    def __init__(
        self,
        embedding_service,
        collection_name="gramsetu_documents",
        persist_directory=None
    ):

        if embedding_service is None:
            raise ValueError(
                "An embedding service must be provided."
            )

        self.embedding_service = embedding_service

        self.dimension = embedding_service.get_dimension()

        if (
            isinstance(self.dimension, bool)
            or not isinstance(self.dimension, int)
            or self.dimension <= 0
        ):
            raise ValueError(
                "Embedding dimension must be a positive integer."
            )

        if (
            not isinstance(collection_name, str)
            or not collection_name.strip()
        ):
            raise ValueError(
                "Collection name must be a non-empty string."
            )

        self.collection_name = collection_name

        if persist_directory is None:

            persist_directory = (
                Path(__file__).resolve().parent.parent
                / "vector_db"
            )

        self.persist_directory = Path(persist_directory)

        self.persist_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.database_path = (
            self.persist_directory / "gramsetu.db"
        )

        self.create_tables()

        print(
            f"SQLite Vector Store initialized: {self.database_path}"
        )

    # --------------------------------------------------
    # 2. DATABASE CONNECTION
    # --------------------------------------------------

    def _connect(self):

        """
        Creates a new SQLite connection.
        """

        connection = sqlite3.connect(
            str(self.database_path),
            timeout=30
        )

        connection.row_factory = sqlite3.Row

        return connection

    # --------------------------------------------------
    # 3. DATABASE TABLE CREATION
    # --------------------------------------------------

    def create_tables(self):

        """
        Creates the document chunks table and indexes.
        """

        connection = self._connect()

        try:

            cursor = connection.cursor()

            cursor.execute("""

                CREATE TABLE IF NOT EXISTS document_chunks (

                    id TEXT PRIMARY KEY,

                    collection_name TEXT NOT NULL,

                    document_id TEXT NOT NULL,

                    file_name TEXT NOT NULL,

                    chunk_id INTEGER NOT NULL,

                    text TEXT NOT NULL,

                    embedding BLOB NOT NULL,

                    embedding_dimension INTEGER NOT NULL,

                    metadata TEXT,

                    start_char INTEGER,

                    end_char INTEGER,

                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                    UNIQUE (
                        collection_name,
                        document_id,
                        chunk_id
                    )

                )

            """)

            cursor.execute("""

                CREATE INDEX IF NOT EXISTS
                idx_document_id

                ON document_chunks (
                    collection_name,
                    document_id
                )

            """)

            cursor.execute("""

                CREATE INDEX IF NOT EXISTS
                idx_collection_name

                ON document_chunks (
                    collection_name
                )

            """)

            connection.commit()

        finally:

            connection.close()

    # --------------------------------------------------
    # 4. EMBEDDING SERIALIZATION
    # --------------------------------------------------

    def _serialize_embedding(self, embedding):

        """
        Converts a numerical embedding into binary format.

        Each value is stored as a 32-bit floating-point number.
        """

        if not isinstance(embedding, (list, tuple)):
            raise TypeError(
                "Embedding must be a list or tuple."
            )

        if len(embedding) != self.dimension:
            raise ValueError(
                f"Expected embedding dimension {self.dimension}, "
                f"received {len(embedding)}."
            )

        values = []

        for value in embedding:

            if isinstance(value, bool):
                raise TypeError(
                    "Embedding values must be numeric."
                )

            try:

                number = float(value)

            except (TypeError, ValueError, OverflowError) as error:

                raise TypeError(
                    "Embedding values must be numeric."
                ) from error

            if not math.isfinite(number):
                raise ValueError(
                    "Embedding values must be finite."
                )

            values.append(number)

        return struct.pack(
            f"<{self.dimension}f",
            *values
        )

    # --------------------------------------------------
    # 5. EMBEDDING DESERIALIZATION
    # --------------------------------------------------

    def _deserialize_embedding(self, binary_data):

        """
        Converts a binary BLOB back into a numerical vector.
        """

        expected_size = self.dimension * 4

        if len(binary_data) != expected_size:
            raise ValueError(
                "Stored embedding has an invalid binary size."
            )

        return list(
            struct.unpack(
                f"<{self.dimension}f",
                binary_data
            )
        )

    # --------------------------------------------------
    # 6. COSINE SIMILARITY
    # --------------------------------------------------

    @staticmethod
    def cosine_similarity(vector_a, vector_b):

        """
        Calculates cosine similarity between two vectors.

        Result range:
            -1 to 1
        """

        if len(vector_a) != len(vector_b):
            raise ValueError(
                "Vectors must have the same dimensions."
            )

        dot_product = sum(
            a * b
            for a, b in zip(vector_a, vector_b)
        )

        magnitude_a = math.sqrt(
            sum(a * a for a in vector_a)
        )

        magnitude_b = math.sqrt(
            sum(b * b for b in vector_b)
        )

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        similarity = (
            dot_product /
            (magnitude_a * magnitude_b)
        )

        return max(-1.0, min(1.0, similarity))

    # --------------------------------------------------
    # 7. INSERT OR REPLACE DOCUMENT CHUNKS
    # --------------------------------------------------

    def add_chunks(
        self,
        document_id,
        file_name,
        chunks
    ):

        """
        Generates embeddings and safely replaces all
        existing chunks belonging to a document.

        All database changes happen in one transaction.

        If insertion fails, the previous document data
        remains unchanged.
        """

        # ----------------------------------------------
        # 1. INPUT VALIDATION
        # ----------------------------------------------

        if (
            not isinstance(document_id, str)
            or not document_id.strip()
        ):
            raise ValueError(
                "Document ID must be a non-empty string."
            )

        if (
            not isinstance(file_name, str)
            or not file_name.strip()
        ):
            raise ValueError(
                "File name must be a non-empty string."
            )

        if not isinstance(chunks, list):
            raise TypeError(
                "Chunks must be provided as a list."
            )

        if not chunks:
            raise ValueError(
                "At least one chunk is required."
            )

        texts = []
        chunk_ids = []

        # ----------------------------------------------
        # 2. VALIDATE CHUNKS
        # ----------------------------------------------

        for index, chunk in enumerate(chunks):

            if not isinstance(chunk, dict):
                raise TypeError(
                    "Every chunk must be a dictionary."
                )

            text = chunk.get("text")

            if not isinstance(text, str) or not text.strip():
                raise ValueError(
                    f"Chunk {index} contains invalid text."
                )

            chunk_id = chunk.get("chunk_id", index)

            if (
                isinstance(chunk_id, bool)
                or not isinstance(chunk_id, int)
                or chunk_id < 0
            ):
                raise ValueError(
                    "Chunk IDs must be non-negative integers."
                )

            if chunk_id in chunk_ids:
                raise ValueError(
                    "Duplicate chunk IDs found."
                )

            chunk_ids.append(chunk_id)
            texts.append(text)

        # ----------------------------------------------
        # 3. GENERATE EMBEDDINGS
        # ----------------------------------------------

        embeddings = (
            self.embedding_service.generate_embeddings(texts)
        )

        if (
            not isinstance(embeddings, (list, tuple))
            or len(embeddings) != len(chunks)
        ):
            raise ValueError(
                "Number of embeddings does not match "
                "number of chunks."
            )

        # ----------------------------------------------
        # 4. PREPARE DATABASE RECORDS
        # ----------------------------------------------

        records = []

        for index, chunk in enumerate(chunks):

            chunk_id = chunk_ids[index]
            text = texts[index]
            embedding = embeddings[index]

            binary_embedding = (
                self._serialize_embedding(embedding)
            )

            metadata = chunk.get("metadata", {})

            if not isinstance(metadata, dict):
                raise TypeError(
                    "Chunk metadata must be a dictionary."
                )

            metadata_json = json.dumps(
                metadata,
                ensure_ascii=False
            )

            start_char = chunk.get("start_char")
            end_char = chunk.get("end_char")

            if start_char is not None:

                if (
                    isinstance(start_char, bool)
                    or not isinstance(start_char, int)
                    or start_char < 0
                ):
                    raise ValueError(
                        "start_char must be a non-negative integer."
                    )

            if end_char is not None:

                if (
                    isinstance(end_char, bool)
                    or not isinstance(end_char, int)
                    or end_char < 0
                ):
                    raise ValueError(
                        "end_char must be a non-negative integer."
                    )

            if (
                start_char is not None
                and end_char is not None
                and end_char < start_char
            ):
                raise ValueError(
                    "end_char cannot be smaller than start_char."
                )

            unique_id = f"{document_id}_{chunk_id}"

            records.append((

                unique_id,
                self.collection_name,
                document_id,
                file_name,
                chunk_id,
                text,
                binary_embedding,
                self.dimension,
                metadata_json,
                start_char,
                end_char

            ))

        # ----------------------------------------------
        # 5. ATOMIC DATABASE REPLACEMENT
        # ----------------------------------------------

        connection = self._connect()

        try:

            cursor = connection.cursor()

            # Delete previous chunks belonging to this
            # document in the current collection.

            cursor.execute("""

                DELETE FROM document_chunks

                WHERE collection_name = ?
                AND document_id = ?

            """, (
                self.collection_name,
                document_id
            ))

            # Insert all newly prepared chunks.

            cursor.executemany("""

                INSERT INTO document_chunks (

                    id,
                    collection_name,
                    document_id,
                    file_name,
                    chunk_id,
                    text,
                    embedding,
                    embedding_dimension,
                    metadata,
                    start_char,
                    end_char

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            """, records)

            # Commit deletion and insertion together.
            connection.commit()

            return len(records)

        except Exception:

            # Restore previous data if anything fails.
            connection.rollback()

            raise

        finally:

            connection.close()

    # --------------------------------------------------
    # 8. GET ALL STORED CHUNKS
    # --------------------------------------------------

    def get_all_chunks(self):

        """
        Retrieves all document chunks.

        Embeddings are not returned.
        """

        connection = self._connect()

        try:

            cursor = connection.cursor()

            cursor.execute("""

                SELECT

                    id,
                    document_id,
                    file_name,
                    chunk_id,
                    text,
                    metadata,
                    start_char,
                    end_char

                FROM document_chunks

                WHERE collection_name = ?

                ORDER BY document_id, chunk_id

            """, (self.collection_name,))

            rows = cursor.fetchall()

            results = []

            for row in rows:

                results.append({

                    "id": row["id"],

                    "text": row["text"],

                    "metadata": {

                        "document_id": row["document_id"],

                        "file_name": row["file_name"],

                        "chunk_id": row["chunk_id"],

                        "start_char": row["start_char"],

                        "end_char": row["end_char"],

                        **json.loads(row["metadata"] or "{}")

                    }

                })

            return results

        finally:

            connection.close()

    # --------------------------------------------------
    # 9. SIMILARITY SEARCH
    # --------------------------------------------------

    def search(
        self,
        query,
        top_k=5
    ):

        """
        Searches stored chunks using cosine similarity.

        Steps:
            1. Generate query embedding.
            2. Retrieve stored embeddings.
            3. Calculate cosine similarity.
            4. Sort by similarity.
            5. Return top matching chunks.

        Uses exact similarity search.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError(
                "Search query must be a non-empty string."
            )

        if (
            isinstance(top_k, bool)
            or not isinstance(top_k, int)
            or top_k <= 0
        ):
            raise ValueError(
                "top_k must be a positive integer."
            )

        query_embedding = (
            self.embedding_service.generate_embedding(query)
        )

        query_embedding = [
            float(value)
            for value in query_embedding
        ]

        if len(query_embedding) != self.dimension:
            raise ValueError(
                "Query embedding dimension mismatch."
            )

        if not all(
            math.isfinite(value)
            for value in query_embedding
        ):
            raise ValueError(
                "Query embedding contains invalid values."
            )

        if not any(query_embedding):
            return []

        connection = self._connect()

        try:

            cursor = connection.cursor()

            cursor.execute("""

                SELECT

                    id,
                    document_id,
                    file_name,
                    chunk_id,
                    text,
                    embedding,
                    embedding_dimension,
                    metadata,
                    start_char,
                    end_char

                FROM document_chunks

                WHERE collection_name = ?

            """, (self.collection_name,))

            rows = cursor.fetchall()

            results = []

            for row in rows:

                if row["embedding_dimension"] != self.dimension:
                    raise ValueError(
                        "Stored embedding dimension does not "
                        "match the current embedding service."
                    )

                stored_embedding = (
                    self._deserialize_embedding(
                        row["embedding"]
                    )
                )

                similarity = self.cosine_similarity(
                    query_embedding,
                    stored_embedding
                )

                distance = 1.0 - similarity

                results.append({

                    "id": row["id"],

                    "text": row["text"],

                    "metadata": {

                        "document_id": row["document_id"],

                        "file_name": row["file_name"],

                        "chunk_id": row["chunk_id"],

                        "start_char": row["start_char"],

                        "end_char": row["end_char"],

                        **json.loads(row["metadata"] or "{}")

                    },

                    "distance": distance,

                    "similarity": similarity

                })

            results.sort(
                key=lambda item: item["similarity"],
                reverse=True
            )

            return results[:top_k]

        finally:

            connection.close()

    # --------------------------------------------------
    # 10. DELETE DOCUMENT
    # --------------------------------------------------

    def delete_document(self, document_id):

        """
        Deletes all chunks belonging to a document.

        Returns the number of deleted chunks.
        """

        if (
            not isinstance(document_id, str)
            or not document_id.strip()
        ):
            raise ValueError(
                "Document ID must be a non-empty string."
            )

        connection = self._connect()

        try:

            cursor = connection.cursor()

            cursor.execute("""

                DELETE FROM document_chunks

                WHERE collection_name = ?

                AND document_id = ?

            """, (
                self.collection_name,
                document_id
            ))

            deleted_count = cursor.rowcount

            connection.commit()

            return deleted_count

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()

    # --------------------------------------------------
    # 11. COUNT STORED CHUNKS
    # --------------------------------------------------

    def count(self):

        """
        Returns the total number of stored chunks
        in the current collection.
        """

        connection = self._connect()

        try:

            cursor = connection.cursor()

            cursor.execute("""

                SELECT COUNT(*)

                FROM document_chunks

                WHERE collection_name = ?

            """, (self.collection_name,))

            return cursor.fetchone()[0]

        finally:

            connection.close()


# --------------------------------------------------
# 12. LOCAL TESTING
# --------------------------------------------------

if __name__ == "__main__":

    import shutil

    from embeddings import (
        HashingEmbeddingProvider,
        EmbeddingService
    )

    print("\nGRAMSETU SQLITE VECTOR STORE")
    print("============================")

    provider = HashingEmbeddingProvider(
        dimension=384
    )

    embedding_service = EmbeddingService(provider)

    test_directory = (
        Path(__file__).resolve().parent.parent
        / "test_vector_db"
    )

    vector_store = VectorStore(

        embedding_service=embedding_service,

        collection_name="gramsetu_test_collection",

        persist_directory=test_directory

    )

    sample_chunks = [

        {
            "chunk_id": 0,
            "text": (
                "Government schemes provide financial "
                "assistance to farmers."
            ),
            "start_char": 0,
            "end_char": 72
        },

        {
            "chunk_id": 1,
            "text": (
                "Students can apply for government "
                "scholarships to support their education."
            ),
            "start_char": 73,
            "end_char": 150
        },

        {
            "chunk_id": 2,
            "text": (
                "Farmers receive agricultural subsidies "
                "from the government."
            ),
            "start_char": 151,
            "end_char": 220
        }

    ]

    test_document_id = "test_document_001"

    try:

        # TEST 1: INSERT CHUNKS

        print("\nTEST 1: INSERT DOCUMENT CHUNKS")
        print("------------------------------")

        inserted = vector_store.add_chunks(
            document_id=test_document_id,
            file_name="Sample.txt",
            chunks=sample_chunks
        )

        print("Inserted chunks:", inserted)

        # TEST 2: COUNT CHUNKS

        print("\nTEST 2: COUNT CHUNKS")
        print("--------------------")

        total = vector_store.count()

        print("Total stored chunks:", total)

        # TEST 3: RETRIEVE ALL CHUNKS

        print("\nTEST 3: RETRIEVE ALL CHUNKS")
        print("---------------------------")

        all_chunks = vector_store.get_all_chunks()

        for chunk in all_chunks:

            print("\nChunk ID:", chunk["id"])
            print("Text:", chunk["text"])
            print("Metadata:", chunk["metadata"])

        # TEST 4: EMBEDDING SERIALIZATION

        print("\nTEST 4: EMBEDDING SERIALIZATION")
        print("-------------------------------")

        original_embedding = (
            embedding_service.generate_embedding(
                "Government schemes help farmers."
            )
        )

        serialized = (
            vector_store._serialize_embedding(
                original_embedding
            )
        )

        restored = (
            vector_store._deserialize_embedding(
                serialized
            )
        )

        print("Original dimension:", len(original_embedding))
        print("Restored dimension:", len(restored))

        serialization_pass = (
            len(original_embedding) == len(restored)
            and all(
                math.isclose(
                    a,
                    b,
                    rel_tol=1e-6,
                    abs_tol=1e-6
                )
                for a, b in zip(
                    original_embedding,
                    restored
                )
            )
        )

        # TEST 5: COSINE SIMILARITY

        print("\nTEST 5: COSINE SIMILARITY")
        print("-------------------------")

        similarity = VectorStore.cosine_similarity(
            original_embedding,
            restored
        )

        print("Similarity:", round(similarity, 4))

        # TEST 6: SIMILARITY SEARCH

        print("\nTEST 6: SIMILARITY SEARCH")
        print("-------------------------")

        search_results = vector_store.search(
            query="Government assistance for farmers",
            top_k=3
        )

        for index, result in enumerate(
            search_results,
            start=1
        ):

            print(f"\nResult {index}")
            print("Text:", result["text"])

            print(
                "Similarity:",
                round(result["similarity"], 4)
            )

            print(
                "Distance:",
                round(result["distance"], 4)
            )

        # TEST 7: DOCUMENT DELETION

        print("\nTEST 7: DELETE DOCUMENT")
        print("-----------------------")

        deleted = vector_store.delete_document(
            test_document_id
        )

        print("Deleted chunks:", deleted)
        print("Remaining chunks:", vector_store.count())

        # FINAL VALIDATION

        print("\nFINAL VALIDATION")
        print("----------------")

        validations = {

            "Insertion": inserted == len(sample_chunks),

            "Counting": total == len(sample_chunks),

            "Retrieval": len(all_chunks) == len(sample_chunks),

            "Serialization": serialization_pass,

            "Cosine similarity": math.isclose(
                similarity,
                1.0,
                rel_tol=1e-6,
                abs_tol=1e-6
            ),

            "Search": len(search_results) == len(sample_chunks),

            "Deletion": deleted == len(sample_chunks),

            "Empty after deletion": vector_store.count() == 0

        }

        for name, passed in validations.items():

            print(
                f"{name}:",
                "PASS" if passed else "FAIL"
            )

        if all(validations.values()):

            print("\nALL VECTOR STORE TESTS PASSED.")

        else:

            print("\nSOME TESTS FAILED.")

    finally:

        if test_directory.exists():

            shutil.rmtree(test_directory)

            print("\nTemporary test database cleaned up.")
