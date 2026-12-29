"""
GramSetu - RAG Pipeline Integration

Coordinates document processing, embedding generation,
SQLite storage, retrieval, context building,
response generation, and source citations.
"""

import uuid

from document_loader import load_document
from text_chunker import chunk_text

from embeddings import EmbeddingService
from vector_store import VectorStore

from retrieval import Retriever
from context_builder import ContextBuilder
from response_generator import ResponseGenerator
from source_citations import SourceCitationManager


class RAGPipeline:
    """
    Complete Retrieval-Augmented Generation pipeline.
    """

    def __init__(
        self,
        embedding_service,
        llm_provider,
        collection_name="gramsetu_documents",
        persist_directory=None,
        chunk_size=500,
        overlap=100,
        top_k=5,
        min_similarity=0.0,
        max_context_length=4000
    ):

        if not isinstance(embedding_service, EmbeddingService):
            raise TypeError(
                "embedding_service must be an EmbeddingService."
            )

        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive.")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError(
                "overlap must be smaller than chunk_size."
            )

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        self.embedding_service = embedding_service

        self.chunk_size = chunk_size
        self.overlap = overlap
        self.top_k = top_k

        # Initialize SQLite vector storage.
        self.vector_store = VectorStore(
            embedding_service=embedding_service,
            collection_name=collection_name,
            persist_directory=persist_directory
        )

        # Initialize retrieval.
        self.retriever = Retriever(
            self.vector_store
        )

        # Initialize context builder.
        self.context_builder = ContextBuilder(
            max_context_length=max_context_length,
            min_similarity=min_similarity
        )

        # Initialize response generator.
        self.response_generator = ResponseGenerator(
            llm_provider=llm_provider
        )

        # Initialize source citations.
        self.citation_manager = SourceCitationManager()

    # --------------------------------------------------
    # DOCUMENT INGESTION
    # --------------------------------------------------

    def ingest_document(self, file_path, document_id=None):
        """
        Load, process, embed, and store a document.

        Returns:
            Dictionary containing ingestion information.
        """

        # Step 1: Load document.
        document = load_document(file_path)

        # Step 2: Generate text chunks.
        chunks = chunk_text(
            document["text"],
            chunk_size=self.chunk_size,
            overlap=self.overlap
        )

        if not chunks:
            raise ValueError(
                "No text chunks could be generated."
            )

        # Step 3: Generate document ID if not supplied.
        if document_id is None:
            document_id = str(uuid.uuid4())

        # Step 4: Store chunks and their embeddings.
        stored_chunks = self.vector_store.add_chunks(
            document_id=document_id,
            file_name=document["file_name"],
            chunks=chunks
        )

        return {
            "document_id": document_id,
            "file_name": document["file_name"],
            "file_type": document["file_type"],
            "page_count": document["page_count"],
            "character_count": document["character_count"],
            "chunk_count": len(chunks),
            "stored_chunks": stored_chunks,
            "success": True
        }

    # --------------------------------------------------
    # QUESTION ANSWERING
    # --------------------------------------------------

    def ask_question(self, question, top_k=None):
        """
        Retrieve relevant document information
        and generate a cited answer.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError(
                "Question must be a non-empty string."
            )

        if top_k is None:
            top_k = self.top_k

        if (
            isinstance(top_k, bool)
            or not isinstance(top_k, int)
            or top_k <= 0
        ):
            raise ValueError(
                "top_k must be a positive integer."
            )

        # Step 1: Retrieve relevant document chunks.
        retrieved_results = self.retriever.retrieve(
            query=question,
            top_k=top_k
        )

        # Step 2: Build context.
        context_data = self.context_builder.build_context(
            retrieved_results
        )

        # Step 3: Generate an answer.
        generated_response = (
            self.response_generator.generate_response(
                question=question,
                context_data=context_data
            )
        )

        # Step 4: Extract citations only from chunks
        # actually included in the generated context.
        citation_inputs = [
            {
                "metadata": {
                    "document_id": source["document_id"],
                    "file_name": source["file_name"]
                }
            }
            for source in context_data["sources"]
        ]

        source_references = (
            self.citation_manager.extract_sources(
                citation_inputs
            )
        )

        # Step 5: Attach citations to the answer.
        answer = generated_response["answer"]

        if source_references:
            answer = self.citation_manager.attach_citations(
                answer,
                source_references
            )

        return {
            "answer": answer,
            "raw_answer": generated_response["answer"],
            "sources": source_references,
            "retrieved_chunk_count": len(retrieved_results),
            "context_chunk_count": context_data["chunk_count"],
            "context_length": context_data["context_length"],
            "success": generated_response["success"]
        }

    # --------------------------------------------------
    # DATABASE INFORMATION
    # --------------------------------------------------

    def get_document_count(self):
        """Return the total number of stored chunks."""

        return self.vector_store.count()

    # --------------------------------------------------
    # DOCUMENT DELETION
    # --------------------------------------------------

    def delete_document(self, document_id):
        """Delete all chunks belonging to a document."""

        return self.vector_store.delete_document(
            document_id
        )