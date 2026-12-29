import unittest

from source_citations import SourceCitationManager


class TestSourceCitationManager(unittest.TestCase):

    def setUp(self):
        self.manager = SourceCitationManager()

        self.results = [
            {
                "text": "Government schemes support farmers.",
                "metadata": {
                    "document_id": "doc_001",
                    "file_name": "Agriculture.pdf"
                }
            },
            {
                "text": "Farmers receive financial assistance.",
                "metadata": {
                    "document_id": "doc_001",
                    "file_name": "Agriculture.pdf"
                }
            },
            {
                "text": "Students can apply for scholarships.",
                "metadata": {
                    "document_id": "doc_002",
                    "file_name": "Scholarships.pdf"
                }
            }
        ]

    def test_extract_unique_sources(self):
        sources = self.manager.extract_sources(self.results)

        self.assertEqual(len(sources), 2)

    def test_source_numbering(self):
        sources = self.manager.extract_sources(self.results)

        self.assertEqual(sources[0]["source_number"], 1)
        self.assertEqual(sources[1]["source_number"], 2)

    def test_format_citations(self):
        sources = self.manager.extract_sources(self.results)
        citations = self.manager.format_citations(sources)

        self.assertIn("[1] Agriculture.pdf", citations)
        self.assertIn("[2] Scholarships.pdf", citations)

    def test_empty_sources(self):
        citations = self.manager.format_citations([])

        self.assertEqual(
            citations,
            "No source documents available."
        )

    def test_attach_citations(self):
        sources = self.manager.extract_sources(self.results)

        answer = "Farmers can receive government assistance."

        final_answer = self.manager.attach_citations(
            answer,
            sources
        )

        self.assertIn(answer, final_answer)
        self.assertIn("[1] Agriculture.pdf", final_answer)

    def test_missing_metadata(self):
        results = [
            {
                "text": "Sample content.",
                "metadata": {}
            }
        ]

        sources = self.manager.extract_sources(results)

        self.assertEqual(sources, [])

    def test_invalid_results(self):
        with self.assertRaises(TypeError):
            self.manager.extract_sources("invalid")

    def test_invalid_answer(self):
        with self.assertRaises(TypeError):
            self.manager.attach_citations(123, [])


if __name__ == "__main__":
    unittest.main()