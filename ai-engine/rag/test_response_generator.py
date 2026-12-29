
"""
GramSetu - Response Generator Tests

Tests:
1. Prompt construction
2. Successful response generation
3. Context-grounded prompt instructions
4. Empty context handling
5. Invalid question handling
6. Invalid input handling
7. Language model error handling
"""

import sys
import unittest
from pathlib import Path

# --------------------------------------------------
# IMPORT CONFIGURATION
# --------------------------------------------------

RAG_DIRECTORY = Path(__file__).resolve().parent
sys.path.insert(0, str(RAG_DIRECTORY))

from response_generator import (
    LLMProvider,
    ResponseGenerator
)


# --------------------------------------------------
# MOCK LLM PROVIDER
# --------------------------------------------------

class MockLLMProvider(LLMProvider):
    """
    Simulates an AI language model for testing.

    It does not call an actual AI service.
    """

    def __init__(self, response=None, should_fail=False):

        self.response = response or (
            "Government schemes provide financial "
            "assistance to farmers."
        )

        self.should_fail = should_fail
        self.last_prompt = None

    def generate(self, prompt: str) -> str:

        self.last_prompt = prompt

        if self.should_fail:
            raise RuntimeError("Simulated LLM failure.")

        return self.response


# --------------------------------------------------
# TEST CLASS
# --------------------------------------------------

class TestResponseGenerator(unittest.TestCase):

    def setUp(self):

        self.mock_provider = MockLLMProvider()

        self.generator = ResponseGenerator(
            llm_provider=self.mock_provider
        )

        self.sample_question = (
            "What financial assistance is available for farmers?"
        )

        self.sample_context = (
            "SOURCE 1: GovernmentSchemes.pdf\n"
            "Government schemes provide financial "
            "assistance to farmers."
        )

        self.sample_context_data = {
            "context": self.sample_context,
            "sources": [
                {
                    "document_id": "doc_001",
                    "file_name": "GovernmentSchemes.pdf",
                    "chunk_id": 0,
                    "similarity": 0.85
                }
            ],
            "chunk_count": 1,
            "context_length": len(self.sample_context)
        }

    # --------------------------------------------------
    # TEST 1: PROMPT CONSTRUCTION
    # --------------------------------------------------

    def test_prompt_construction(self):

        prompt = self.generator.build_prompt(
            question=self.sample_question,
            context=self.sample_context
        )

        self.assertIn(
            self.sample_question,
            prompt
        )

        self.assertIn(
            self.sample_context,
            prompt
        )

        self.assertIn(
            "SYSTEM INSTRUCTIONS:",
            prompt
        )

        self.assertIn(
            "USER QUESTION:",
            prompt
        )

        print("PASS: Prompt construction")

    # --------------------------------------------------
    # TEST 2: SUCCESSFUL RESPONSE GENERATION
    # --------------------------------------------------

    def test_successful_response_generation(self):

        result = self.generator.generate_response(
            question=self.sample_question,
            context_data=self.sample_context_data
        )

        self.assertTrue(result["success"])

        self.assertEqual(
            result["answer"],
            self.mock_provider.response
        )

        self.assertEqual(
            result["sources"],
            self.sample_context_data["sources"]
        )

        print("PASS: Successful response generation")

    # --------------------------------------------------
    # TEST 3: CONTEXT-GROUNDED PROMPT INSTRUCTIONS
    # --------------------------------------------------

    def test_context_grounded_instructions(self):

        self.generator.generate_response(
            question=self.sample_question,
            context_data=self.sample_context_data
        )

        prompt = self.mock_provider.last_prompt

        self.assertIn(
            "Do not invent facts",
            prompt
        )

        self.assertIn(
            "DOCUMENT CONTEXT:",
            prompt
        )

        self.assertIn(
            "available documents",
            prompt
        )

        print("PASS: Context-grounded instructions")

    # --------------------------------------------------
    # TEST 4: EMPTY CONTEXT HANDLING
    # --------------------------------------------------

    def test_empty_context(self):

        empty_context_data = {
            "context": "",
            "sources": []
        }

        result = self.generator.generate_response(
            question=self.sample_question,
            context_data=empty_context_data
        )

        self.assertFalse(result["success"])

        self.assertEqual(result["sources"], [])

        self.assertIn(
            "do not contain enough information",
            result["answer"]
        )

        print("PASS: Empty context handling")

    # --------------------------------------------------
    # TEST 5: INVALID QUESTION HANDLING
    # --------------------------------------------------

    def test_invalid_question(self):

        invalid_questions = [
            "",
            "   ",
            None
        ]

        for question in invalid_questions:

            with self.subTest(question=question):

                with self.assertRaises(ValueError):

                    self.generator.generate_response(
                        question=question,
                        context_data=self.sample_context_data
                    )

        print("PASS: Invalid question handling")

    # --------------------------------------------------
    # TEST 6: INVALID INPUT HANDLING
    # --------------------------------------------------

    def test_invalid_input_handling(self):

        # Invalid context data type
        with self.assertRaises(TypeError):

            self.generator.generate_response(
                question=self.sample_question,
                context_data="invalid"
            )

        # Invalid context type
        with self.assertRaises(TypeError):

            self.generator.generate_response(
                question=self.sample_question,
                context_data={
                    "context": 123,
                    "sources": []
                }
            )

        # Invalid sources type
        with self.assertRaises(TypeError):

            self.generator.generate_response(
                question=self.sample_question,
                context_data={
                    "context": self.sample_context,
                    "sources": "invalid"
                }
            )

        print("PASS: Invalid input handling")

    # --------------------------------------------------
    # TEST 7: LANGUAGE MODEL ERROR HANDLING
    # --------------------------------------------------

    def test_language_model_error_handling(self):

        failing_provider = MockLLMProvider(
            should_fail=True
        )

        failing_generator = ResponseGenerator(
            llm_provider=failing_provider
        )

        result = failing_generator.generate_response(
            question=self.sample_question,
            context_data=self.sample_context_data
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["answer"],
            "Unable to generate a response at this time."
        )

        self.assertIn("error", result)

        print("PASS: Language model error handling")


# --------------------------------------------------
# RUN TESTS
# --------------------------------------------------

if __name__ == "__main__":

    print("\nGRAMSETU RESPONSE GENERATOR TESTS")
    print("=" * 45)

    unittest.main(verbosity=2)
