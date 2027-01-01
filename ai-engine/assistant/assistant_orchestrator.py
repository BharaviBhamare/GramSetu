
"""
GRAMSETU AI - ASSISTANT ORCHESTRATOR
Main AI Coordination Module

Languages:
Marathi, Hindi, English
"""

from datetime import datetime

try:
    from user_query_handler import (
        handle_user_query,
        get_conversation,
        clear_conversation
    )
except ImportError:
    from .user_query_handler import (
        handle_user_query,
        get_conversation,
        clear_conversation
    )


class AssistantOrchestrator:

    def __init__(self):
        self.is_initialized = True
        self.total_requests = 0

        print("GramSetu AI Assistant Orchestrator Initialized")

    # -----------------------------------------
    # INPUT VALIDATION
    # -----------------------------------------

    @staticmethod
    def validate_input(user_id, query):

        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("Valid user_id is required")

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query cannot be empty")

        return True

    # -----------------------------------------
    # PROCESS USER REQUEST
    # -----------------------------------------

    def process_request(
        self,
        user_id,
        query,
        preferred_language=None,
        rag_result=None,
    ):

        try:
            self.validate_input(user_id, query)

            query = query.strip()

            self.total_requests += 1

            # Process query using User Query Handler
            result = handle_user_query(
                user_id,
                query,
                preferred_language=preferred_language,
                rag_result=rag_result,
            )

            if not isinstance(result, dict):
                raise TypeError("Invalid response from User Query Handler")

            if not result.get("success"):
                return {
                    "success": False,
                    "user_id": user_id,
                    "user_query": query,
                    "error": result.get(
                        "error",
                        "Request processing failed"
                    ),
                    "timestamp": datetime.now().isoformat()
                }

            # Final structured response
            return {
                "success": True,

                "user_id": user_id,
                "user_query": query,

                "language": result.get("language"),
                "language_name": result.get("language_name"),

                "intent": result.get("intent"),
                "intent_confidence": result.get(
                    "intent_confidence", 0.0
                ),

                "topic": result.get("topic"),

                "selected_tool": result.get("selected_tool"),
                "selected_route": result.get("selected_route"),

                "ai_response": result.get("ai_response"),
                "citations": result.get("citations", []),
                "provider": result.get("provider", "rule_based"),
                "grounded": result.get("grounded", False),

                "follow_up_questions": result.get(
                    "follow_up_questions", []
                ),

                "conversation_messages": result.get(
                    "conversation_messages", []
                ),

                "total_messages": result.get(
                    "total_messages", 0
                ),

                "orchestrator": "GramSetu AI",
                "timestamp": datetime.now().isoformat()
            }

        except Exception as error:

            print("ORCHESTRATOR ERROR:", error)

            return {
                "success": False,
                "user_id": user_id,
                "user_query": query,
                "error": str(error),
                "timestamp": datetime.now().isoformat()
            }

    # -----------------------------------------
    # CONVERSATION HISTORY
    # -----------------------------------------

    def get_user_history(self, user_id):

        try:
            if not isinstance(user_id, str) or not user_id.strip():
                raise ValueError("Valid user_id is required")

            return {
                "success": True,
                "history": get_conversation(user_id)
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    # -----------------------------------------
    # CLEAR USER CONVERSATION
    # -----------------------------------------

    def clear_user_history(self, user_id):

        try:
            if not isinstance(user_id, str) or not user_id.strip():
                raise ValueError("Valid user_id is required")

            result = clear_conversation(user_id)

            return {
                "success": True,
                "result": result
            }

        except Exception as error:

            return {
                "success": False,
                "error": str(error)
            }

    # -----------------------------------------
    # SYSTEM STATUS
    # -----------------------------------------

    def get_status(self):

        return {
            "success": True,
            "system": "GramSetu AI",
            "module": "Assistant Orchestrator",
            "status": "active",
            "supported_languages": [
                "Marathi",
                "Hindi",
                "English"
            ],
            "total_requests": self.total_requests,
            "timestamp": datetime.now().isoformat()
        }


# ---------------------------------------------
# GLOBAL ORCHESTRATOR INSTANCE
# ---------------------------------------------

assistant_orchestrator = AssistantOrchestrator()


# ---------------------------------------------
# PUBLIC FUNCTIONS
# ---------------------------------------------

def process_user_request(
    user_id,
    query,
    preferred_language=None,
    rag_result=None,
):

    return assistant_orchestrator.process_request(
        user_id,
        query,
        preferred_language=preferred_language,
        rag_result=rag_result,
    )


def get_user_history(user_id):

    return assistant_orchestrator.get_user_history(user_id)


def clear_user_history(user_id):

    return assistant_orchestrator.clear_user_history(user_id)


def get_orchestrator_status():

    return assistant_orchestrator.get_status()


# ---------------------------------------------
# BUILT-IN TESTING
# ---------------------------------------------

if __name__ == "__main__":

    print("\n======================================")
    print("GRAMSETU AI - ASSISTANT ORCHESTRATOR TEST")
    print("======================================")

    test_cases = [
        ("user_001", "Hello GramSetu"),
        ("user_001", "मला शेतीची माहिती पाहिजे"),
        ("user_002", "मुझे खेती की जानकारी चाहिए"),
        ("user_003", "Tell me about cotton farming"),
        ("user_004", "आज हवामान कसे आहे?"),
        ("user_005", "I need help with my studies"),
        ("user_006", "Who are you?")
    ]

    for index, (user_id, query) in enumerate(test_cases, 1):

        print(f"\nTEST CASE {index}")
        print("--------------------------------------")

        result = process_user_request(user_id, query)

        print("USER ID:", result.get("user_id"))
        print("USER QUERY:", result.get("user_query"))
        print("LANGUAGE:", result.get("language"))
        print("INTENT:", result.get("intent"))
        print("TOPIC:", result.get("topic"))
        print("SELECTED TOOL:", result.get("selected_tool"))
        print("AI RESPONSE:", result.get("ai_response"))
        print("FOLLOW-UP QUESTIONS:", result.get("follow_up_questions"))
        print("SUCCESS:", result.get("success"))

        if not result.get("success"):
            print("ERROR:", result.get("error"))

    print("\n======================================")
    print("ORCHESTRATOR SYSTEM STATUS")
    print("======================================")

    print(get_orchestrator_status())

    print("\n======================================")
    print("ALL TESTS COMPLETED")
    print("======================================")
