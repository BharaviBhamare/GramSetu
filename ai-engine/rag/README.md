# GramSetu – RAG Pipeline

## 1. Overview

The GramSetu RAG (Retrieval-Augmented Generation) Pipeline is responsible for processing documents, storing their content as searchable vector representations, retrieving relevant information, and generating context-based responses.

The purpose of this module is to help users discover information from government documents and other verified resources.

The pipeline is designed to provide relevant answers grounded in retrieved document content, along with source references.

The current implementation uses SQLite for persistent vector storage, semantic embeddings for text representation, and Python-based cosine similarity for document retrieval.

---

## 2. Objectives

The main objectives of this module are:

- Load and extract text from different document formats.
- Divide documents into smaller, manageable text chunks.
- Generate numerical embeddings for text.
- Store document chunks, embeddings, and metadata persistently.
- Retrieve relevant chunks based on user queries.
- Construct context from retrieved information.
- Generate context-grounded responses through an LLM provider interface.
- Attach source references to generated responses.
- Support document updates, deletion, and safe re-ingestion.

---

## 3. RAG Pipeline Architecture

The pipeline follows these stages:

```text
             DOCUMENT INPUT
                    |
                    v
              DOCUMENT LOADER
                    |
                    v
               TEXT CHUNKER
                    |
                    v
             EMBEDDING SERVICE
                    |
                    v
             SQLITE VECTOR STORE
                    |
                    |
USER QUERY          |
    |               |
    v               |
QUERY EMBEDDING     |
    |               |
    v               |
    +----> SIMILARITY SEARCH
                    |
                    v
             RETRIEVAL MODULE
                    |
                    v
              CONTEXT BUILDER
                    |
                    v
            RESPONSE GENERATOR
                    |
                    v
              SOURCE CITATIONS
                    |
                    v
              FINAL RESPONSE
```

### Pipeline Explanation

1. Document Loader extracts readable text from uploaded documents.
2. Text Chunker divides extracted text into smaller chunks.
3. Embedding Service converts document chunks into numerical vectors.
4. SQLite Vector Store saves chunks, embeddings, and metadata.
5. When a user asks a question, the same embedding service converts the query into a vector.
6. Retrieval Module searches for relevant chunks using cosine similarity.
7. Context Builder prepares the retrieved information for response generation.
8. Response Generator creates a response using the available context.
9. Source Citation Manager attaches references to the response.

---

## 4. Project Structure

```text
ai-engine/
|
├── rag/
│   |
│   ├── document_loader.py
│   ├── text_extractor.py
│   ├── text_chunker.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retrieval.py
│   ├── context_builder.py
│   ├── response_generator.py
│   ├── source_citations.py
│   |
│   ├── rag_pipeline.py
│   |
│   ├── test_response_generator.py
│   ├── test_source_citations.py
│   ├── test_retrieval.py
│   ├── test_context_builder.py
│   ├── test_rag_pipeline.py
│   ├── test_document_management.py
│   ├── test_persistence.py
│   |
│   └── README.md
|
├── requirements.txt
|
└── vector_db/
    └── gramsetu.db
```

The database directory is created automatically when the vector store is initialized.

Test scripts may create temporary databases for isolated testing.

---

## 5. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| SQLite | Persistent document and embedding storage |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| PyTorch | Local embedding model execution |
| Hugging Face Transformers | Tokenization and model loading |
| Hugging Face Hub | Optional hosted embedding provider |
| Python numerical operations | Cosine similarity calculations |
| Python unittest | Automated testing |
| Hashing Embeddings | Testing-only embedding provider |

### Important Storage Decision

ChromaDB was initially considered for vector storage.

However, its gRPC native dependency encountered a Windows application-control restriction in the development environment.

Therefore, SQLite was selected as the storage solution.

The implementation stores embeddings as serialized numerical vectors and performs exact cosine similarity calculations in Python.

This means the current implementation uses a linear search over stored vectors rather than an approximate nearest-neighbour index.

No additional SQLite package is required because `sqlite3` is included in Python's standard library.

---

## 6. Module Descriptions

### 6.1 Document Loader – document_loader.py

Responsible for loading documents and extracting readable text.

Supported formats:

- PDF
- DOCX
- TXT

Main functionality:

- File validation.
- File format detection.
- Text extraction.
- Empty document validation.
- Character counting.
- PDF page counting.

### 6.2 Text Extractor – text_extractor.py

Reserved for additional text extraction and preparation functionality.

The main PDF, DOCX, and TXT extraction functionality currently resides in `document_loader.py`.

### 6.3 Text Chunker – text_chunker.py

Divides extracted text into smaller chunks.

Features:

- Sentence-aware chunking.
- Configurable chunk size.
- Configurable overlap.
- Long sentence handling.
- Character position tracking.

Chunking helps retrieve relevant sections instead of processing entire documents at once.

### 6.4 Embedding Service – embeddings.py

Converts text into numerical vector representations.

The module follows a provider-based architecture, allowing different embedding implementations to be used through a common interface.

Three providers are currently implemented.

**SentenceTransformerProvider**

Uses the pretrained model:

`sentence-transformers/all-MiniLM-L6-v2`

Although the provider retains the name `SentenceTransformerProvider`, its current implementation uses Hugging Face Transformers and PyTorch directly instead of importing the `sentence-transformers` library.

The implementation:

- Loads the tokenizer using `AutoTokenizer`.
- Loads the model using `AutoModel`.
- Generates token embeddings.
- Applies attention-mask-based mean pooling.
- Performs L2 normalization.
- Generates 384-dimensional embeddings.
- Processes input texts in batches.
- Runs the model on CPU.

This provider has been independently tested through the embedding service and SQLite vector store.

**HashingEmbeddingProvider**

Generates deterministic numerical vectors using feature hashing.

It is primarily intended for:

- Unit testing.
- Storage validation.
- Embedding serialization testing.
- Retrieval mechanics testing.

Important: Hashing embeddings are not semantic embeddings and should not be used as a replacement for the local Transformer-based provider when evaluating semantic retrieval quality.

**RemoteEmbeddingProvider**

Provides an optional hosted embedding implementation through Hugging Face Inference Providers.

It uses:

- Hugging Face Hub.
- An environment-based API token.
- A hosted embedding model.

This provider is implemented but has not yet been validated against the current RAG pipeline.

### 6.5 SQLite Vector Store – vector_store.py

Responsible for persistent storage and similarity search.

Features:

- SQLite database initialization.
- Document chunk storage.
- Embedding serialization.
- Embedding deserialization.
- Metadata storage.
- Cosine similarity calculation.
- Similarity-based search.
- Document deletion.
- Document replacement.

The vector store maintains document information such as:

- Document ID.
- File name.
- Chunk ID.
- Chunk text.
- Embedding.
- Embedding dimension.
- Custom metadata.
- Character positions.
- Creation timestamp.

The vector store obtains the embedding dimension dynamically from the configured embedding service.

It uses the same embedding provider for document chunks and query embeddings.

Important: Embeddings from different providers must not be mixed in the same collection, even when they have the same dimensions, because their vector representations are different.

### 6.6 Retrieval Module – retrieval.py

Retrieves relevant document chunks for a user query.

Features:

- Query-based retrieval.
- Configurable top-k results.
- Similarity threshold filtering.

### 6.7 Context Builder – context_builder.py

Constructs the context supplied to the response generator.

Features:

- Similarity filtering.
- Maximum context length.
- Source extraction.
- Complete chunk preservation.
- Context length tracking.

### 6.8 Response Generator – response_generator.py

Provides an interface for generating responses from retrieved document context.

Features:

- LLM provider abstraction.
- System instruction management.
- Prompt construction.
- Context-grounded response generation.
- Empty context handling.
- Error handling.

A mock LLM provider is currently used for integration testing.

A real LLM provider has not yet been connected.

### 6.9 Source Citations – source_citations.py

Responsible for identifying and formatting document references.

Features:

- Source extraction.
- Duplicate source removal.
- Source numbering.
- Citation formatting.
- Citation attachment to responses.

### 6.10 RAG Pipeline – rag_pipeline.py

Integrates the individual modules into a single workflow.

Main operations:

- `ingest_document()` – Loads, chunks, embeds, and stores documents.
- `ask_question()` – Retrieves relevant information and generates a response.
- `get_document_count()` – Returns the stored chunk count.
- `delete_document()` – Deletes a document and its stored chunks.

---

## 7. Document Management and Data Integrity

The vector store supports safe document replacement.

When an existing document is re-ingested, its previous chunks are replaced with the newly generated chunks.

This prevents outdated chunks from remaining in the database.

### Atomic Document Replacement

The replacement process follows these steps:

1. Validate the document chunks.
2. Generate embeddings.
3. Prepare the new database records.
4. Begin the SQLite transaction.
5. Delete the existing chunks for that document.
6. Insert the new chunks.
7. Commit the transaction.

If insertion fails, the transaction is rolled back.

This ensures that the previous document data is preserved instead of leaving the database partially updated.

### Document Management Features

- Initial document ingestion.
- Re-ingestion with fewer chunks.
- Re-ingestion with more chunks.
- Preservation of unrelated documents.
- Transaction rollback on insertion failure.
- Empty chunk rejection.
- Document deletion.

---

## 8. Installation and Setup

### Step 1: Navigate to the Project

Open PowerShell and navigate to the GramSetu project directory.

```powershell
cd C:\Users\pooja\GramSetu\GramSetu
```

### Step 2: Activate Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
pip install -r ai-engine/requirements.txt
```

The requirements file includes the dependencies for local semantic embeddings and optional hosted embedding support.

SQLite does not require a separate pip installation.

### Step 4: Verify SQLite

```powershell
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

---

## 9. Running the RAG Pipeline

Run commands from the main GramSetu project directory.

### Run Individual Modules

Document Loader:

```powershell
python ai-engine/rag/document_loader.py
```

Text Chunker:

```powershell
python ai-engine/rag/text_chunker.py
```

Embedding Module:

```powershell
python ai-engine/rag/embeddings.py
```

SQLite Vector Store:

```powershell
python ai-engine/rag/vector_store.py
```

### Run the Integrated Pipeline Tests

```powershell
python ai-engine/rag/test_rag_pipeline.py
```

---

## 10. Testing

The project uses Python's built-in `unittest` framework.

### Available Test Commands

Retrieval:

```powershell
python ai-engine/rag/test_retrieval.py
```

Context Builder:

```powershell
python ai-engine/rag/test_context_builder.py
```

Response Generator:

```powershell
python ai-engine/rag/test_response_generator.py
```

Source Citations:

```powershell
python ai-engine/rag/test_source_citations.py
```

Document Management:

```powershell
python ai-engine/rag/test_document_management.py
```

Persistence:

```powershell
python ai-engine/rag/test_persistence.py write
```

```powershell
python ai-engine/rag/test_persistence.py read
```

Integrated RAG Pipeline:

```powershell
python ai-engine/rag/test_rag_pipeline.py
```

Vector Store:

```powershell
python ai-engine/rag/vector_store.py
```

Embedding Module:

```powershell
python ai-engine/rag/embeddings.py
```

### Additional Validation

Compile all Python files:

```powershell
python -m compileall -q ai-engine/rag
```

---

## 11. Current Implementation Status

| Component | Status |
|---|---|
| Document Loading | Implemented and tested |
| PDF Extraction | Implemented and tested |
| DOCX Extraction | Implemented and tested |
| TXT Extraction | Implemented and tested |
| Text Chunking | Implemented and tested |
| Embedding Provider Interface | Implemented |
| Local Semantic Embeddings | Implemented and independently tested |
| Hashing Embeddings | Implemented and tested |
| Remote Embedding Provider | Implemented, not yet validated |
| SQLite Vector Store | Implemented and tested |
| Embedding Serialization | Implemented and tested |
| Cosine Similarity | Implemented and tested |
| Similarity Search | Implemented and tested |
| Document Retrieval | Implemented and tested |
| Context Construction | Implemented and tested |
| Response Generator Architecture | Implemented and tested with mock LLM |
| Source Citations | Implemented and tested |
| Integrated RAG Pipeline | Implemented and tested |
| Document Re-ingestion | Implemented and tested |
| Transaction Rollback | Implemented and tested |
| Persistence Across Processes | Verified |
| Small-scale Semantic Retrieval Integration | Passed |
| Large-scale Semantic Retrieval Evaluation | Pending |
| Real LLM Integration | Pending |
| Backend Integration | Pending |

---

## 12. Current Testing Results

The existing regression and document management test suites have passed.

| Test Suite | Tests | Result |
|---|---:|---|
| SQLite Vector Store | 8 validations | PASS |
| RAG Pipeline Integration | 9 tests | PASS |
| Document Management | 6 tests | PASS |
| **Total regression and document management tests** | **15 tests** | **PASS** |

Additional validations have also been completed:

| Validation | Result |
|---|---|
| Embedding Module | PASS |
| Local Transformer Embedding Generation | PASS |
| 384-Dimensional Embedding Validation | PASS |
| Embedding Normalization | PASS |
| Small-scale Semantic Similarity Test | PASS |
| SQLite Semantic Retrieval Integration | PASS |
| Python Compilation | PASS |

These tests verify the current implementation, embedding generation, storage, and integration mechanics.

The small-scale semantic retrieval test used a limited sample dataset containing agricultural assistance, scholarships, and programming-related documents.

It does not establish retrieval quality across a large collection of government documents.

Response generation tests currently use a mock LLM provider and do not verify responses from a real language model.

---

## 13. Current Limitations

The following improvements are still required:

1. Connect a real LLM provider.
2. Evaluate semantic retrieval using representative government documents and queries.
3. Measure retrieval quality using suitable evaluation metrics.
4. Improve retrieval efficiency for larger document collections.
5. Integrate the RAG pipeline with the main GramSetu backend.
6. Validate the optional remote embedding provider.
7. Implement additional document processing capabilities as required.

SQLite currently performs exact cosine similarity calculations over stored embeddings using Python.

This approach is suitable for the current development stage but may require optimization as the document collection grows.

The current local embedding provider runs on CPU, so embedding generation time may increase when processing large document collections.

---

## 14. Future Improvements

Planned improvements include:

- Real LLM integration.
- Improved semantic retrieval.
- Retrieval ranking optimization.
- Multilingual document support.
- OCR integration for scanned documents.
- Better document metadata management.
- Backend API integration.
- More extensive retrieval evaluation.
- Production-ready error handling and logging.

---

## 15. Conclusion

The GramSetu RAG Pipeline establishes the foundation for document-based information retrieval and context-grounded response generation.

The current implementation supports document loading, chunking, semantic embedding generation, persistent SQLite storage, similarity-based retrieval, context construction, response generation through a provider interface, and source citations.

It also includes a testing-only hashing provider, optional hosted embedding support, and document replacement safeguards using SQLite transactions.

The implementation has passed its current regression tests, document management tests, embedding validations, and small-scale semantic retrieval integration tests.

The next development stage will focus on real LLM integration, broader semantic retrieval evaluation, and integration with the main GramSetu application.