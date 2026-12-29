
from abc import ABC, abstractmethod


# --------------------------------------------------
# 1. LLM PROVIDER INTERFACE
# --------------------------------------------------

class LLMProvider(ABC):
    """
    Abstract interface for language model providers.

    Different AI providers can implement this interface.
    """

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """
        Generate a response from the supplied prompt.

        Args:
            prompt: Complete prompt for the language model.

        Returns:
            Generated text response.
        """
        pass


# --------------------------------------------------
# 2. RESPONSE GENERATOR
# --------------------------------------------------

class ResponseGenerator:
    """
    Generates answers using retrieved document context.
    """

    def __init__(
        self,
        llm_provider: LLMProvider,
        system_instruction: str = None
    ):
        """
        Initialize the response generator.

        Args:
            llm_provider: Language model provider.
            system_instruction: Instructions for answer generation.
        """

        if not isinstance(llm_provider, LLMProvider):
            raise TypeError(
                "llm_provider must implement LLMProvider."
            )

        self.llm_provider = llm_provider

        self.system_instruction = (
            system_instruction
            or (
                "You are GramSetu, a document intelligence assistant. "
                "Answer questions using only the information provided "
                "in the document context. Do not invent facts or "
                "introduce unsupported information. If the context "
                "does not contain enough information, clearly state "
                "that the available documents do not provide the answer. "
                "Keep answers clear, accurate, and easy to understand."
            )
        )

    # --------------------------------------------------
    # BUILD PROMPT
    # --------------------------------------------------

    def build_prompt(self, question: str, context: str) -> str:
        """
        Construct a prompt using the question and context.

        Args:
            question: User's question.
            context: Retrieved document context.

        Returns:
            Complete prompt string.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(context, str):
            raise TypeError("Context must be a string.")

        if not context.strip():
            raise ValueError("Context cannot be empty.")

        prompt = f"""
SYSTEM INSTRUCTIONS:
{self.system_instruction}

DOCUMENT CONTEXT:
-----------------
{context.strip()}

USER QUESTION:
--------------
{question.strip()}

ANSWER:
"""

        return prompt.strip()

    # --------------------------------------------------
    # GENERATE RESPONSE
    # --------------------------------------------------

    def generate_response(self, question: str, context_data: dict):
        """
        Generate an answer using structured context data.

        Args:
            question: User's question.
            context_data: Output from ContextBuilder.build_context().

        Returns:
            Dictionary containing answer and source information.
        """

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty.")

        if not isinstance(context_data, dict):
            raise TypeError("context_data must be a dictionary.")

        context = context_data.get("context", "")
        sources = context_data.get("sources", [])

        if not isinstance(context, str):
            raise TypeError("Context must be a string.")

        if not isinstance(sources, list):
            raise TypeError("Sources must be a list.")

        # Handle missing document context
        if not context.strip():

            return {
                "answer": (
                    "The available documents do not contain "
                    "enough information to answer this question."
                ),
                "sources": [],
                "success": False
            }

        # Prepare prompt
        prompt = self.build_prompt(
            question=question,
            context=context
        )

        try:

            # Generate answer through the configured provider
            answer = self.llm_provider.generate(prompt)

            if not isinstance(answer, str):
                raise TypeError(
                    "The language model must return a string."
                )

            if not answer.strip():
                raise ValueError(
                    "The language model returned an empty response."
                )

            return {
                "answer": answer.strip(),
                "sources": sources,
                "success": True
            }

        except Exception as error:

            return {
                "answer": (
                    "Unable to generate a response at this time."
                ),
                "sources": [],
                "success": False,
                "error": str(error)
            }