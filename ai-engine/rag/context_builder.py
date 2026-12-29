
"""
GramSetu - Context Builder Module

This module organizes retrieved document chunks
into structured context for AI response generation.

Responsibilities:
1. Format retrieved document chunks.
2. Preserve source metadata.
3. Filter results using similarity thresholds.
4. Control maximum context length.
5. Return structured context and source information.
"""


class ContextBuilder:
    """
    Builds structured context from retrieved documents.
    """

    def __init__(
        self,
        max_context_length: int = 4000,
        min_similarity: float = 0.0
    ):
        """
        Initialize the context builder.

        Args:
            max_context_length: Maximum context characters.
            min_similarity: Minimum similarity score.
        """

        if (
            not isinstance(max_context_length, int)
            or isinstance(max_context_length, bool)
        ):
            raise TypeError(
                "max_context_length must be an integer."
            )

        if max_context_length <= 0:
            raise ValueError(
                "max_context_length must be greater than zero."
            )

        if not isinstance(min_similarity, (int, float)):
            raise TypeError(
                "min_similarity must be a number."
            )

        if not 0 <= min_similarity <= 1:
            raise ValueError(
                "min_similarity must be between 0 and 1."
            )

        self.max_context_length = max_context_length
        self.min_similarity = min_similarity

    # --------------------------------------------------
    # FILTER RETRIEVED RESULTS
    # --------------------------------------------------

    def filter_results(self, results):
        """
        Filter retrieved chunks using similarity threshold.

        Args:
            results: List of retrieved document chunks.

        Returns:
            Filtered list of chunks.
        """

        if not isinstance(results, list):
            raise TypeError("results must be a list.")

        filtered_results = []

        for result in results:

            if not isinstance(result, dict):
                raise TypeError(
                    "Each retrieval result must be a dictionary."
                )

            similarity = result.get("similarity")

            if not isinstance(similarity, (int, float)):
                raise ValueError(
                    "Each result must contain a numeric similarity."
                )

            if not 0 <= similarity <= 1:
                raise ValueError(
                    "Similarity must be between 0 and 1."
                )

            if similarity >= self.min_similarity:
                filtered_results.append(result)

        return filtered_results

    # --------------------------------------------------
    # BUILD SOURCE INFORMATION
    # --------------------------------------------------

    @staticmethod
    def extract_sources(results):
        """
        Extract unique source information.

        Args:
            results: Retrieved document chunks.

        Returns:
            List of source dictionaries.
        """

        sources = []
        seen_sources = set()

        for result in results:

            metadata = result.get("metadata", {})

            document_id = metadata.get("document_id")
            file_name = metadata.get("file_name")

            source_key = (document_id, file_name)

            if source_key not in seen_sources:

                seen_sources.add(source_key)

                sources.append({
                    "document_id": document_id,
                    "file_name": file_name
                })

        return sources

    # --------------------------------------------------
    # BUILD CONTEXT
    # --------------------------------------------------

    def build_context(self, results):
        """
        Build structured context from retrieved chunks.

        Args:
            results: List of retrieved document chunks.

        Returns:
            Dictionary containing:
            - context
            - sources
            - chunk_count
            - context_length
        """

        filtered_results = self.filter_results(results)

        context_parts = []
        used_sources = []

        current_length = 0

        for index, result in enumerate(
            filtered_results,
            start=1
        ):

            text = result.get("text")

            if not isinstance(text, str):
                raise ValueError(
                    "Each result must contain text."
                )

            if not text.strip():
                continue

            metadata = result.get("metadata", {})

            file_name = metadata.get(
                "file_name",
                "Unknown document"
            )

            source_label = f"SOURCE {index}: {file_name}"

            formatted_chunk = (
                f"{source_label}\n"
                f"{text.strip()}"
            )

            # Account for the separator between chunks.
            separator = "\n\n" if context_parts else ""
            required_length = len(separator) + len(formatted_chunk)

            remaining_space = (
                self.max_context_length - current_length
            )

            # Stop if the next complete chunk cannot fit.
            if required_length > remaining_space:
                break

            context_parts.append(
                separator + formatted_chunk
            )

            current_length += required_length

            used_sources.append({
                "document_id": metadata.get("document_id"),
                "file_name": file_name,
                "chunk_id": metadata.get("chunk_id"),
                "similarity": result.get("similarity")
            })

        context = "".join(context_parts)

        return {
            "context": context,
            "sources": used_sources,
            "chunk_count": len(used_sources),
            "context_length": len(context)
        }
