"""
GramSetu - Embedding Generation Module

This module converts text into numerical vectors.

Supported providers:
1. Sentence Transformers - Actual semantic embeddings.
2. Hashing Embedding Provider - Local testing without ML dependencies.

The hashing provider is not a replacement for semantic embeddings.
"""

import hashlib
import math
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
# 2. SENTENCE TRANSFORMERS PROVIDER
# --------------------------------------------------

class SentenceTransformerProvider(EmbeddingProvider):

    """
    Generates actual semantic embeddings using
    Sentence Transformers.

    Import is delayed until the provider is created.
    """

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        try:
            from sentence_transformers import SentenceTransformer

        except Exception as error:

            raise RuntimeError(
                "Sentence Transformers could not be loaded. "
                "Check the installed dependencies and "
                "Windows application-control restrictions."
            ) from error

        try:
            self.model = SentenceTransformer(model_name)

        except Exception as error:

            raise RuntimeError(
                f"Could not load embedding model: {model_name}"
            ) from error

        self.dimension = (
            self.model.get_sentence_embedding_dimension()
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

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings.tolist()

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
# 4. EMBEDDING SERVICE
# --------------------------------------------------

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