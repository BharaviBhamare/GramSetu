"""
GramSetu - Source Citation Module

This module manages source references for retrieved documents
and attaches those references to generated answers.
"""


class SourceCitationManager:

    def __init__(self):
        """Initialize the source citation manager."""
        pass

    def extract_sources(self, results):
        """
        Extract unique source documents from retrieved results.

        Args:
            results (list): Retrieved document chunks.

        Returns:
            list: Unique source documents with numbered references.
        """

        if not isinstance(results, list):
            raise TypeError("Results must be a list.")

        sources = []
        seen_sources = set()

        for result in results:

            if not isinstance(result, dict):
                raise TypeError("Each result must be a dictionary.")

            metadata = result.get("metadata", {})

            if not isinstance(metadata, dict):
                continue

            document_id = metadata.get("document_id")
            file_name = metadata.get("file_name")

            # Skip results without identifiable source information.
            if not document_id and not file_name:
                continue

            # Use document ID when available to identify unique documents.
            source_key = document_id or file_name

            if source_key in seen_sources:
                continue

            seen_sources.add(source_key)

            sources.append({
                "source_number": len(sources) + 1,
                "document_id": document_id,
                "file_name": file_name or "Unknown document"
            })

        return sources

    def format_citations(self, sources):
        """
        Format source documents as numbered citations.

        Args:
            sources (list): Source document information.

        Returns:
            str: Formatted source references.
        """

        if not isinstance(sources, list):
            raise TypeError("Sources must be a list.")

        if not sources:
            return "No source documents available."

        citation_lines = ["Sources:"]

        for source in sources:

            if not isinstance(source, dict):
                raise TypeError("Each source must be a dictionary.")

            source_number = source.get("source_number")
            file_name = source.get("file_name")

            if not isinstance(source_number, int):
                raise ValueError("Each source must have a valid source number.")

            if not isinstance(file_name, str) or not file_name.strip():
                file_name = "Unknown document"

            citation_lines.append(
                f"[{source_number}] {file_name}"
            )

        return "\n".join(citation_lines)

    def attach_citations(self, answer, sources):
        """
        Attach formatted source references to an answer.

        Args:
            answer (str): Generated answer.
            sources (list): Source documents.

        Returns:
            str: Answer followed by source references.
        """

        if not isinstance(answer, str):
            raise TypeError("Answer must be a string.")

        if not answer.strip():
            raise ValueError("Answer cannot be empty.")

        citations = self.format_citations(sources)

        return f"{answer.strip()}\n\n{citations}"