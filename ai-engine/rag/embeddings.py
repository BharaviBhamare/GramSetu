"""
GramSetu - Embedding Generation Module

This module converts text into numerical vectors.

Supported providers:
1. Sentence Transformers - Actual semantic embeddings.
2. Hugging Face Remote - Hosted semantic embeddings.
3. Hashing Embedding Provider - Local testing without ML dependencies.

The hashing provider is not a replacement for semantic embeddings.
"""

import hashlib
import math
import os

from pathlib import Path
from abc import ABC, abstractmethod


# --------------------------------------------------
# 1. EMBEDDING PROVIDER INTERFACE
# --------------------------------------------------

class EmbeddingProvider(ABC):

    """
    Base interface for all embedding providers.

    Every embedding provider must implement
    generate_embeddings() and get_dimension().
    """

    @abstractmethod
    def generate_embeddings(self, texts):
        pass

    @abstractmethod
    def get_dimension(self):
        pass


# --------------------------------------------------
# 2. LOCAL TRANSFORMER EMBEDDING PROVIDER
# --------------------------------------------------

class SentenceTransformerProvider(EmbeddingProvider):

    """
    Generates semantic embeddings using a locally loaded
    Transformer model through Hugging Face Transformers.

    Uses PyTorch for mean pooling and vector normalization.

    This implementation avoids the sentence-transformers
    package and its scikit-learn dependency.
    """

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        batch_size=32
    ):

        try:
            import torch
            from transformers import AutoTokenizer, AutoModel

        except Exception as error:
            raise RuntimeError(
                "PyTorch or Transformers could not be loaded."
            ) from error

        if not isinstance(batch_size, int) or batch_size <= 0:
            raise ValueError(
                "Batch size must be a positive integer."
            )

        self.torch = torch
        self.batch_size = batch_size

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name
            )

            self.model = AutoModel.from_pretrained(
                model_name
            )

            self.model.to("cpu")
            self.model.eval()

        except Exception as error:
            raise RuntimeError(
                f"Could not load embedding model: {model_name}"
            ) from error

        self.dimension = int(
            self.model.config.hidden_size
        )

    def generate_embeddings(self, texts):

        if not texts:
            return []

        if not all(
            isinstance(text, str) and text.strip()
            for text in texts
        ):
            raise ValueError(
                "All input texts must be non-empty strings."
            )

        torch = self.torch
        embeddings = []

        for start in range(0, len(texts), self.batch_size):

            batch_texts = texts[
                start:start + self.batch_size
            ]

            inputs = self.tokenizer(
                batch_texts,
                padding=True,
                truncation=True,
                max_length=256,
                return_tensors="pt"
            )

            with torch.inference_mode():

                outputs = self.model(**inputs)

                token_embeddings = outputs.last_hidden_state

                attention_mask = inputs["attention_mask"]

                mask = attention_mask.unsqueeze(-1).to(
                    token_embeddings.dtype
                )

                # Calculate mean pooling.
                summed_embeddings = torch.sum(
                    token_embeddings * mask,
                    dim=1
                )

                summed_mask = torch.clamp(
                    mask.sum(dim=1),
                    min=1e-9
                )

                pooled_embeddings = (
                    summed_embeddings / summed_mask
                )

                # Normalize each embedding.
                normalized_embeddings = torch.nn.functional.normalize(
                    pooled_embeddings,
                    p=2,
                    dim=1
                )

                embeddings.extend(
                    normalized_embeddings.cpu().tolist()
                )

        return embeddings

    def get_dimension(self):

        return self.dimension

# --------------------------------------------------
# 3. HASHING EMBEDDING PROVIDER
# --------------------------------------------------

class HashingEmbeddingProvider(EmbeddingProvider):

    """
    Generates deterministic numerical vectors using
    feature hashing.

    This provider is intended for development and testing.

    IMPORTANT:
    These vectors are NOT semantic embeddings.
    """

    def __init__(self, dimension=384):

        if not isinstance(dimension, int) or dimension <= 0:
            raise ValueError(
                "Embedding dimension must be a positive integer."
            )

        self.dimension = dimension

    def generate_embeddings(self, texts):

        if not texts:
            return []

        embeddings = []

        for text in texts:

            if not isinstance(text, str) or not text.strip():
                raise ValueError(
                    "All input texts must be non-empty strings."
                )

            vector = [0.0] * self.dimension

            words = text.lower().split()

            for word in words:

                hashed = hashlib.sha256(
                    word.encode("utf-8")
                ).digest()

                index = int.from_bytes(
                    hashed[:4],
                    byteorder="big"
                ) % self.dimension

                sign = 1 if hashed[4] % 2 == 0 else -1

                vector[index] += sign

            # Normalize the vector.
            magnitude = math.sqrt(
                sum(value * value for value in vector)
            )

            if magnitude > 0:

                vector = [
                    value / magnitude
                    for value in vector
                ]

            embeddings.append(vector)

        return embeddings

    def get_dimension(self):

        return self.dimension


# --------------------------------------------------
# 4. REMOTE EMBEDDING PROVIDER
# --------------------------------------------------

class RemoteEmbeddingProvider(EmbeddingProvider):

    """
    Generates semantic embeddings using Hugging Face
    Inference Providers and DeepInfra.

    Model:
        Qwen/Qwen3-Embedding-0.6B

    Output dimension:
        1024
    """

    def __init__(
        self,
        model_name="Qwen/Qwen3-Embedding-0.6B",
        dimension=1024
    ):

        try:
            from dotenv import load_dotenv
            from huggingface_hub import InferenceClient

        except ImportError as error:
            raise RuntimeError(
                "Required packages are missing. "
                "Install huggingface-hub and python-dotenv."
            ) from error

        # Load .env from the GramSetu project root.
        project_root = Path(__file__).resolve().parents[2]

        load_dotenv(project_root / ".env")

        api_key = os.getenv("HF_TOKEN")

        if not api_key:
            raise RuntimeError(
                "HF_TOKEN was not found. "
                "Configure it in the project root .env file."
            )

        if not isinstance(dimension, int) or not 1 <= dimension <= 1024:
            raise ValueError(
                "Dimension must be between 1 and 1024."
            )

        self.model_name = model_name
        self.dimension = dimension

        try:

            self.client = InferenceClient(
                model=self.model_name,
                provider="deepinfra",
                api_key=api_key
            )

        except Exception as error:

            raise RuntimeError(
                "Could not initialize Hugging Face InferenceClient."
            ) from error

    def generate_embeddings(self, texts):

        if not texts:
            return []

        if not all(
            isinstance(text, str) and text.strip()
            for text in texts
        ):
            raise ValueError(
                "All input texts must be non-empty strings."
            )

        try:

            results = self.client.feature_extraction(
                text=texts,
                model=self.model_name
            )

            # Convert the returned NumPy array into Python lists.
            embeddings = results.tolist()

            if len(embeddings) != len(texts):
                raise RuntimeError(
                    "The number of returned embeddings "
                    "does not match the number of input texts."
                )

            normalized_embeddings = []

            for vector in embeddings:

                if len(vector) != self.dimension:
                    raise RuntimeError(
                        f"Expected {self.dimension} dimensions, "
                        f"received {len(vector)}."
                    )

                vector = [float(value) for value in vector]

                magnitude = math.sqrt(
                    sum(value * value for value in vector)
                )

                if magnitude == 0:
                    raise RuntimeError(
                        "The model returned a zero-magnitude vector."
                    )

                normalized_vector = [
                    value / magnitude
                    for value in vector
                ]

                normalized_embeddings.append(
                    normalized_vector
                )

            return normalized_embeddings

        except Exception as error:

            raise RuntimeError(
                f"Remote embedding generation failed: {error}"
            ) from error

    def get_dimension(self):

        return self.dimension
class EmbeddingService:

    """
    Provides a common interface for generating embeddings.

    Other RAG modules communicate with this service
    instead of depending directly on a particular model.
    """

    def __init__(self, provider):

        if not isinstance(provider, EmbeddingProvider):
            raise TypeError(
                "Provider must implement EmbeddingProvider."
            )

        self.provider = provider

    def generate_embeddings(self, texts):

        return self.provider.generate_embeddings(texts)

    def generate_embedding(self, text):

        embeddings = self.generate_embeddings([text])

        return embeddings[0]

    def get_dimension(self):

        return self.provider.get_dimension()


# --------------------------------------------------
# 5. LOCAL TESTING
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU EMBEDDING MODULE")
    print("------------------------")

    # Use hashing provider for local testing.
    provider = HashingEmbeddingProvider(
        dimension=384
    )

    embedding_service = EmbeddingService(provider)

    sample_texts = [

        "Government schemes provide financial assistance to farmers.",

        "Students can apply for government scholarships.",

        "Farmers receive agricultural subsidies from the government."

    ]

    # Generate embeddings.
    embeddings = embedding_service.generate_embeddings(
        sample_texts
    )

    print("\nEMBEDDING RESULTS")
    print("-----------------")

    print("Total texts:", len(sample_texts))

    print(
        "Embedding dimension:",
        embedding_service.get_dimension()
    )

    print("Total embeddings:", len(embeddings))

    # Display embedding information.
    for index, embedding in enumerate(embeddings, start=1):

        print(
            f"\nText {index}: "
            f"{sample_texts[index - 1]}"
        )

        print("Vector length:", len(embedding))

        # Count non-zero values.
        non_zero_values = sum(
            1 for value in embedding if value != 0
        )

        # Calculate vector magnitude.
        magnitude = math.sqrt(
            sum(value * value for value in embedding)
        )

        print("First 5 values:", embedding[:5])

        print("Non-zero values:", non_zero_values)

        print(
            "Vector magnitude:",
            round(magnitude, 4)
        )

    # Validate generated embeddings.
    print("\nEMBEDDING VALIDATION")
    print("--------------------")

    for index, embedding in enumerate(embeddings, start=1):

        valid = (
            len(embedding) == embedding_service.get_dimension()
            and all(
                isinstance(value, float)
                for value in embedding
            )
            and abs(
                math.sqrt(
                    sum(value * value for value in embedding)
                ) - 1.0
            ) < 1e-6
        )

        print(
            f"Embedding {index}:",
            "PASS" if valid else "FAIL"
        )

    print("\nEmbedding testing completed.")