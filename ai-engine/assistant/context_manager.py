
"""
GramSetu AI - Context Manager
-----------------------------
Manages conversation context using
Conversation Memory.
"""

try:
    from .conversation_memory import conversation_memory
except ImportError:
    from conversation_memory import conversation_memory


class ContextManager:

    def __init__(self, memory=None, max_history=10):

        self.memory = memory or conversation_memory
        self.max_history = max_history

    # Get previous conversation
    def get_previous_context(self, session_id):

        history = self.memory.get_history(session_id)

        return history[-self.max_history:]

    # Check whether previous context exists
    def has_context(self, session_id):

        return len(
            self.get_previous_context(session_id)
        ) > 0

    # Build conversation context
    def build_context(self, session_id, current_message):

        if not isinstance(current_message, str):
            raise ValueError("Message must be a string")

        if not current_message.strip():
            raise ValueError("Message cannot be empty")

        current_message = current_message.strip()

        history = self.get_previous_context(session_id)

        formatted_history = []

        for item in history:

            role = item["role"].capitalize()
            message = item["message"]

            formatted_history.append(
                f"{role}: {message}"
            )

        context_text = "\n".join(formatted_history)

        return {
            "session_id": session_id,
            "current_message": current_message,
            "conversation_history": history,
            "context_text": context_text,
            "has_previous_context": bool(history),
            "history_count": len(history)
        }

    # Add user message to memory
    def add_user_message(self, session_id, message):

        return self.memory.add_message(
            session_id,
            "user",
            message
        )

    # Add assistant response to memory
    def add_assistant_message(self, session_id, message):

        return self.memory.add_message(
            session_id,
            "assistant",
            message
        )

    # Clear conversation context
    def clear_context(self, session_id):

        return self.memory.clear_history(session_id)


# Create instance
context_manager = ContextManager()


# Testing

# Testing
if __name__ == "__main__":

    print("\n===== GRAMSETU CONTEXT MANAGER =====")

    # TEST 1: Basic Conversation
    print("\n--- TEST 1: Basic Conversation ---")

    session1 = "user_001"

    context_manager.add_user_message(
        session1,
        "महाराष्ट्राची राजधानी कोणती?"
    )

    context_manager.add_assistant_message(
        session1,
        "महाराष्ट्राची राजधानी मुंबई आहे."
    )

    result1 = context_manager.build_context(
        session1,
        "तिथली लोकसंख्या किती आहे?"
    )

    print("Current Question:", result1["current_message"])
    print("Previous Context:", result1["has_previous_context"])
    print("History Count:", result1["history_count"])
    print("Conversation:")
    print(result1["context_text"])

    # TEST 2: New User Session
    print("\n--- TEST 2: New User Session ---")

    session2 = "user_002"

    result2 = context_manager.build_context(
        session2,
        "मला शेतीची माहिती पाहिजे."
    )

    print("Current Question:", result2["current_message"])
    print("Previous Context:", result2["has_previous_context"])
    print("History Count:", result2["history_count"])
    print("Expected: False and 0")

    # TEST 3: Multiple Conversation Messages
    print("\n--- TEST 3: Multiple Conversations ---")

    session3 = "user_003"

    context_manager.add_user_message(
        session3,
        "सोयाबीन लागवड कशी करावी?"
    )

    context_manager.add_assistant_message(
        session3,
        "सोयाबीन लागवडीसाठी योग्य जमीन आणि बियाणे निवडा."
    )

    context_manager.add_user_message(
        session3,
        "त्यासाठी कोणती खते वापरावीत?"
    )

    context_manager.add_assistant_message(
        session3,
        "खतांची निवड जमिनीच्या परीक्षणानुसार करावी."
    )

    result3 = context_manager.build_context(
        session3,
        "पाण्याचे व्यवस्थापन कसे करावे?"
    )

    print("Current Question:", result3["current_message"])
    print("Previous Context:", result3["has_previous_context"])
    print("History Count:", result3["history_count"])
    print("Conversation:")
    print(result3["context_text"])

    print("\n===== ALL 3 TESTS COMPLETED =====")
    print("Context Manager Status: Working")
