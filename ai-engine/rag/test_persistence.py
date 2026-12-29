"""
GramSetu - SQLite Persistence Test

Tests whether document chunks remain available
after closing and reopening the database connection.
"""

import sys
from pathlib import Path

# Allow imports from the RAG directory
RAG_DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(RAG_DIRECTORY))

from embeddings import HashingEmbeddingProvider, EmbeddingService
from vector_store import VectorStore


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

TEST_DATABASE = (
    RAG_DIRECTORY.parent / "persistence_test_db"
)

COLLECTION_NAME = "gramsetu_persistence_test"
DOCUMENT_ID = "persistence_doc_001"

embedding_provider = HashingEmbeddingProvider(dimension=384)
embedding_service = EmbeddingService(embedding_provider)

vector_store = VectorStore(
    embedding_service=embedding_service,
    collection_name=COLLECTION_NAME,
    persist_directory=TEST_DATABASE
)


# --------------------------------------------------
# SAMPLE DOCUMENT CHUNKS
# --------------------------------------------------

sample_chunks = [
    {
        "chunk_id": 0,
        "text": "Government schemes provide financial assistance to farmers.",
        "start_char": 0,
        "end_char": 60,
        "metadata": {"category": "agriculture"}
    },
    {
        "chunk_id": 1,
        "text": "Students can apply for government scholarships.",
        "start_char": 61,
        "end_char": 109,
        "metadata": {"category": "education"}
    }
]


# --------------------------------------------------
# WRITE TEST
# --------------------------------------------------

def write_test():

    print("\nDATABASE PERSISTENCE - WRITE TEST")
    print("---------------------------------")

    # Remove previous test records to avoid duplicates
    vector_store.delete_document(DOCUMENT_ID)

    inserted = vector_store.add_chunks(
        document_id=DOCUMENT_ID,
        file_name="PersistenceTest.txt",
        chunks=sample_chunks
    )

    print("Inserted chunks:", inserted)
    print("Database count:", vector_store.count())

    print("\nWRITE TEST COMPLETED.")
    print("Close this Python process before running the read test.")


# --------------------------------------------------
# READ TEST
# --------------------------------------------------

def read_test():

    print("\nDATABASE PERSISTENCE - READ TEST")
    print("--------------------------------")

    # A new VectorStore instance reads the existing database
    stored_chunks = vector_store.get_all_chunks()

    print("Stored chunks:", len(stored_chunks))

    for index, chunk in enumerate(stored_chunks, start=1):

        print(f"\nChunk {index}")
        print("Text:", chunk["text"])
        print("Metadata:", chunk["metadata"])

    if len(stored_chunks) == 2:
        print("\nPERSISTENCE TEST PASSED!")
    else:
        print("\nPERSISTENCE TEST FAILED!")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":

    if len(sys.argv) != 2 or sys.argv[1] not in ["write", "read"]:

        print("Usage:")
        print("python ai-engine/rag/test_persistence.py write")
        print("python ai-engine/rag/test_persistence.py read")

    elif sys.argv[1] == "write":

        write_test()

    elif sys.argv[1] == "read":

        read_test()