"""
GramSetu - Semantic Retrieval Evaluation Runner

This script:
1. Loads the evaluation documents.
2. Generates chunks using the existing text chunker.
3. Creates semantic embeddings using the local Transformer model.
4. Stores chunks in a separate temporary SQLite database.
5. Evaluates retrieval using Precision@K, Recall@K,
   Mean Reciprocal Rank and Hit Rate@K.
6. Automatically removes the temporary database.
"""

import sys
import tempfile

from pathlib import Path


# --------------------------------------------------
# 1. IMPORT EXISTING RAG MODULES
# --------------------------------------------------

RAG_DIRECTORY = Path(__file__).resolve().parent

sys.path.insert(0, str(RAG_DIRECTORY))

from embeddings import (
    EmbeddingService,
    SentenceTransformerProvider
)

from vector_store import VectorStore

from retrieval import Retriever

from text_chunker import chunk_text

from retrieval_evaluation import RetrievalEvaluator

from retrieval_evaluation_dataset import (
    DOCUMENTS,
    TEST_CASES,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    validate_dataset
)


# --------------------------------------------------
# 2. EVALUATION CONFIGURATION
# --------------------------------------------------

TOP_K = 5

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


# --------------------------------------------------
# 3. PREPARE DOCUMENT CHUNKS
# --------------------------------------------------

def prepare_documents():

    """
    Generates chunks for all evaluation documents.

    Uses the existing text_chunker implementation.
    """

    prepared_documents = {}

    for document_id, document in DOCUMENTS.items():

        chunks = chunk_text(
            document["text"],
            chunk_size=CHUNK_SIZE,
            overlap=CHUNK_OVERLAP
        )

        if not chunks:
            raise ValueError(
                f"No chunks generated for {document_id}."
            )

        prepared_documents[document_id] = {

            "file_name": document["file_name"],

            "chunks": chunks

        }

    return prepared_documents


# --------------------------------------------------
# 4. VALIDATE GROUND-TRUTH CHUNK IDS
# --------------------------------------------------

def validate_relevant_chunks(
    prepared_documents,
    test_cases
):

    """
    Checks whether every manually labelled relevant
    chunk ID exists in the generated dataset.
    """

    available_ids = set()

    for document_id, document in prepared_documents.items():

        for chunk in document["chunks"]:

            chunk_id = chunk["chunk_id"]

            available_ids.add(
                f"{document_id}_{chunk_id}"
            )

    for index, test_case in enumerate(test_cases):

        for relevant_id in test_case["relevant_ids"]:

            if relevant_id not in available_ids:

                raise ValueError(
                    f"Unknown relevant chunk ID in "
                    f"test case {index + 1}: {relevant_id}"
                )

    return available_ids


# --------------------------------------------------
# 5. INSERT DOCUMENTS INTO VECTOR STORE
# --------------------------------------------------

def insert_evaluation_documents(
    vector_store,
    prepared_documents
):

    """
    Inserts all generated chunks into the temporary
    SQLite vector store.
    """

    total_chunks = 0

    for document_id, document in prepared_documents.items():

        inserted = vector_store.add_chunks(

            document_id=document_id,

            file_name=document["file_name"],

            chunks=document["chunks"]

        )

        total_chunks += inserted

        print(
            f"Inserted {inserted} chunks: {document_id}"
        )

    return total_chunks


# --------------------------------------------------
# 6. DISPLAY RETRIEVAL RESULTS
# --------------------------------------------------

def display_results(evaluation):

    """
    Displays individual query rankings and
    average retrieval evaluation metrics.
    """

    print("\nINDIVIDUAL QUERY RESULTS")
    print("========================")

    for index, result in enumerate(
        evaluation["query_results"],
        start=1
    ):

        print(f"\nQUERY {index}")
        print("-" * 50)

        print("Question:", result["question"])

        print("\nRetrieved chunks:")

        if not result["retrieved_ids"]:
            print("No chunks retrieved.")

        for rank, chunk_id in enumerate(
            result["retrieved_ids"],
            start=1
        ):

            print(
                f"{rank}. {chunk_id}"
            )

        print(
            "\nRelevant chunks:",
            result["relevant_ids"]
        )

        print(
            "Precision@K:",
            round(result["precision_at_k"], 4)
        )

        print(
            "Recall@K:",
            round(result["recall_at_k"], 4)
        )

        print(
            "Reciprocal Rank:",
            round(result["reciprocal_rank"], 4)
        )

        print(
            "Hit Rate@K:",
            result["hit_rate_at_k"]
        )

    # ----------------------------------------------
    # AVERAGE METRICS
    # ----------------------------------------------

    metrics = evaluation["average_metrics"]

    print("\n\nAVERAGE RETRIEVAL METRICS")
    print("=========================")

    print(
        f"Precision@{evaluation['k']}:",
        round(metrics["precision_at_k"], 4)
    )

    print(
        f"Recall@{evaluation['k']}:",
        round(metrics["recall_at_k"], 4)
    )

    print(
        "Mean Reciprocal Rank (MRR):",
        round(metrics["mrr"], 4)
    )

    print(
        f"Hit Rate@{evaluation['k']}:",
        round(metrics["hit_rate_at_k"], 4)
    )


# --------------------------------------------------
# 7. MAIN EVALUATION
# --------------------------------------------------

def run_evaluation():

    """
    Executes the complete semantic retrieval evaluation.
    """

    print("\nGRAMSETU SEMANTIC RETRIEVAL EVALUATION")
    print("======================================")

    # ----------------------------------------------
    # STEP 1: VALIDATE DATASET
    # ----------------------------------------------

    print("\nSTEP 1: VALIDATING DATASET")
    print("--------------------------")

    validate_dataset()

    print("Dataset validation: PASS")

    # ----------------------------------------------
    # STEP 2: GENERATE DOCUMENT CHUNKS
    # ----------------------------------------------

    print("\nSTEP 2: GENERATING DOCUMENT CHUNKS")
    print("----------------------------------")

    prepared_documents = prepare_documents()

    available_ids = validate_relevant_chunks(
        prepared_documents,
        TEST_CASES
    )

    for document_id, document in prepared_documents.items():

        print(
            f"{document_id}: "
            f"{len(document['chunks'])} chunks"
        )

    print("Total chunks:", len(available_ids))

    print("Ground-truth ID validation: PASS")

    # ----------------------------------------------
    # STEP 3: LOAD SEMANTIC EMBEDDING MODEL
    # ----------------------------------------------

    print("\nSTEP 3: LOADING SEMANTIC EMBEDDING MODEL")
    print("----------------------------------------")

    provider = SentenceTransformerProvider(
        model_name=MODEL_NAME
    )

    embedding_service = EmbeddingService(
        provider
    )

    print("Model:", MODEL_NAME)

    print(
        "Embedding dimension:",
        embedding_service.get_dimension()
    )

    # ----------------------------------------------
    # STEP 4: CREATE TEMPORARY DATABASE
    # ----------------------------------------------

    print("\nSTEP 4: CREATING TEMPORARY VECTOR DATABASE")
    print("-------------------------------------------")

    with tempfile.TemporaryDirectory(
        prefix="gramsetu_retrieval_evaluation_"
    ) as temporary_directory:

        vector_store = VectorStore(

            embedding_service=embedding_service,

            collection_name="retrieval_evaluation",

            persist_directory=temporary_directory

        )

        print("Temporary database initialized.")

        # ------------------------------------------
        # STEP 5: INSERT DOCUMENTS
        # ------------------------------------------

        print("\nSTEP 5: INSERTING EVALUATION DOCUMENTS")
        print("--------------------------------------")

        total_inserted = insert_evaluation_documents(
            vector_store,
            prepared_documents
        )

        if total_inserted != len(available_ids):

            raise RuntimeError(
                "Inserted chunk count does not match "
                "the generated chunk count."
            )

        print("\nTotal inserted chunks:", total_inserted)

        # ------------------------------------------
        # STEP 6: VERIFY STORED CHUNKS
        # ------------------------------------------

        print("\nSTEP 6: VERIFYING STORED CHUNKS")
        print("-------------------------------")

        stored_chunks = vector_store.get_all_chunks()

        stored_ids = {
            chunk["id"] for chunk in stored_chunks
        }

        if stored_ids != available_ids:

            raise RuntimeError(
                "Stored chunk IDs do not match "
                "the generated chunk IDs."
            )

        print("Stored chunk count:", vector_store.count())

        print("Chunk ID verification: PASS")

        # ------------------------------------------
        # STEP 7: INITIALIZE RETRIEVER
        # ------------------------------------------

        print("\nSTEP 7: INITIALIZING RETRIEVER")
        print("------------------------------")

        retriever = Retriever(vector_store)

        print("Retriever initialized successfully.")

        # ------------------------------------------
        # STEP 8: EVALUATE RETRIEVAL
        # ------------------------------------------

        print("\nSTEP 8: RUNNING RETRIEVAL EVALUATION")
        print("------------------------------------")

        evaluation = RetrievalEvaluator.evaluate_retriever(

            retriever=retriever,

            test_cases=TEST_CASES,

            k=TOP_K

        )

        print(
            "Queries evaluated:",
            evaluation["total_queries"]
        )

        # ------------------------------------------
        # STEP 9: DISPLAY RESULTS
        # ------------------------------------------

        display_results(evaluation)

        print("\n\nEVALUATION COMPLETED SUCCESSFULLY.")

    # TemporaryDirectory removes the database here.

    print("Temporary evaluation database cleaned up.")


# --------------------------------------------------
# 8. EXECUTION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    run_evaluation()