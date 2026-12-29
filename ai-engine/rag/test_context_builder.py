
"""
GramSetu - Context Builder Tests

Tests:
1. Context formatting
2. Source metadata extraction
3. Similarity filtering
4. Maximum context length
5. Empty retrieval results
6. Invalid input handling
"""

import sys
import unittest
from pathlib import Path

# --------------------------------------------------
# IMPORT CONFIGURATION
# --------------------------------------------------

RAG_DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(RAG_DIRECTORY))

from context_builder import ContextBuilder


# --------------------------------------------------
# TEST CLASS
# --------------------------------------------------

class TestContextBuilder(unittest.TestCase):

    def setUp(self):

        self.builder = ContextBuilder(
            max_context_length=4000,
            min_similarity=0.3
        )

        self.sample_results = [
            {
                "text": "Government schemes provide financial assistance to farmers.",
                "similarity": 0.85,
                "metadata": {
                    "document_id": "doc_001",
                    "file_name": "GovernmentSchemes.pdf",
                    "chunk_id": 0
                }
            },
            {
                "text": "Students can apply for government scholarships.",
                "similarity": 0.75,
                "metadata": {
                    "document_id": "doc_002",
                    "file_name": "Scholarships.pdf",
                    "chunk_id": 0
                }
            },
            {
                "text": "Farmers receive agricultural subsidies.",
                "similarity": 0.20,
                "metadata": {
                    "document_id": "doc_001",
                    "file_name": "GovernmentSchemes.pdf",
                    "chunk_id": 1
                }
            }
        ]

    # --------------------------------------------------
    # TEST 1: CONTEXT FORMATTING
    # --------------------------------------------------

    def test_context_formatting(self):

        output = self.builder.build_context(
            self.sample_results
        )

        context = output["context"]

        self.assertIn("SOURCE 1:", context)
        self.assertIn("GovernmentSchemes.pdf", context)

        self.assertIn(
            "Government schemes provide financial assistance to farmers.",
            context
        )

        self.assertIn("SOURCE 2:", context)

        self.assertEqual(output["chunk_count"], 2)

        print("PASS: Context formatting")

    # --------------------------------------------------
    # TEST 2: SOURCE METADATA EXTRACTION
    # --------------------------------------------------

    def test_source_metadata_extraction(self):

        filtered_results = self.builder.filter_results(
            self.sample_results
        )

        sources = self.builder.extract_sources(
            filtered_results
        )

        self.assertEqual(len(sources), 2)

        self.assertEqual(
            sources[0]["document_id"],
            "doc_001"
        )

        self.assertEqual(
            sources[0]["file_name"],
            "GovernmentSchemes.pdf"
        )

        print("PASS: Source metadata extraction")

    # --------------------------------------------------
    # TEST 3: SIMILARITY FILTERING
    # --------------------------------------------------

    def test_similarity_filtering(self):

        filtered_results = self.builder.filter_results(
            self.sample_results
        )

        self.assertEqual(len(filtered_results), 2)

        for result in filtered_results:

            self.assertGreaterEqual(
                result["similarity"],
                0.3
            )

        print("PASS: Similarity filtering")

    # --------------------------------------------------
    # TEST 4: MAXIMUM CONTEXT LENGTH
    # --------------------------------------------------

    def test_maximum_context_length(self):

        limited_builder = ContextBuilder(
            max_context_length=100,
            min_similarity=0.3
        )

        output = limited_builder.build_context(
            self.sample_results
        )

        self.assertLessEqual(
            output["context_length"],
            100
        )

        self.assertEqual(
            output["context_length"],
            len(output["context"])
        )

        self.assertEqual(
            output["chunk_count"],
            1
        )

        print("PASS: Maximum context length")

    # --------------------------------------------------
    # TEST 5: EMPTY RETRIEVAL RESULTS
    # --------------------------------------------------

    def test_empty_retrieval_results(self):

        output = self.builder.build_context([])

        self.assertEqual(output["context"], "")
        self.assertEqual(output["sources"], [])
        self.assertEqual(output["chunk_count"], 0)
        self.assertEqual(output["context_length"], 0)

        print("PASS: Empty retrieval results")

    # --------------------------------------------------
    # TEST 6: INVALID INPUT HANDLING
    # --------------------------------------------------

    def test_invalid_input_handling(self):

        # Invalid results type
        with self.assertRaises(TypeError):
            self.builder.filter_results("invalid")

        # Missing similarity score
        with self.assertRaises(ValueError):
            self.builder.filter_results([
                {
                    "text": "Sample document",
                    "metadata": {}
                }
            ])

        # Invalid similarity score
        with self.assertRaises(ValueError):
            self.builder.filter_results([
                {
                    "text": "Sample document",
                    "similarity": 1.5,
                    "metadata": {}
                }
            ])

        # Invalid maximum context length
        with self.assertRaises(ValueError):
            ContextBuilder(max_context_length=0)

        # Invalid similarity threshold
        with self.assertRaises(ValueError):
            ContextBuilder(min_similarity=1.5)

        print("PASS: Invalid input handling")


# --------------------------------------------------
# RUN TESTS
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU CONTEXT BUILDER TESTS")
    print("=" * 45)

    unittest.main(verbosity=2)
