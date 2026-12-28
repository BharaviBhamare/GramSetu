
"""
GramSetu AI - Conversation Memory
---------------------------------
Stores recent conversation history
for each user session.
"""

from collections import deque
from datetime import datetime, timezone
from threading import RLock


class ConversationMemory:

    def __init__(self, max_messages=20):
        self.max_messages = max_messages
        self.sessions = {}
        self.lock = RLock()

    # Create or get session
    def get_session(self, session_id):

        with self.lock:
            if session_id not in self.sessions:
                self.sessions[session_id] = deque(
                    maxlen=self.max_messages
                )

            return self.sessions[session_id]

    # Add new message
    def add_message(self, session_id, role, message):

        if role not in ("user", "assistant"):
            raise ValueError("Invalid role")

        if not isinstance(message, str) or not message.strip():
            raise ValueError("Message cannot be empty")

        new_message = {
            "role": role,
            "message": message.strip(),
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }

        with self.lock:
            session = self.get_session(session_id)
            session.append(new_message)

        return new_message

    # Get conversation history
    def get_history(self, session_id):

        with self.lock:
            session = self.sessions.get(session_id)

            if session is None:
                return []

            return list(session)

    # Get last conversation message
    def get_last_message(self, session_id):

        history = self.get_history(session_id)

        if not history:
            return None

        return history[-1]

    # Clear conversation
    def clear_history(self, session_id):

        with self.lock:
            if session_id in self.sessions:
                del self.sessions[session_id]

            return True

    # Check session
    def session_exists(self, session_id):

        with self.lock:
            return session_id in self.sessions


# Create memory instance
conversation_memory = ConversationMemory()


# Testing
if __name__ == "__main__":

    session_id = "test_user_001"

    conversation_memory.add_message(
        session_id,
        "user",
        "महाराष्ट्राची राजधानी कोणती?"
    )

    conversation_memory.add_message(
        session_id,
        "assistant",
        "महाराष्ट्राची राजधानी मुंबई आहे."
    )

    print("\n===== GRAMSETU CONVERSATION MEMORY =====")

    print("\nConversation History:")

    for msg in conversation_memory.get_history(session_id):
        print(msg["role"], ":", msg["message"])

    print("\nLast Message:")

    print(conversation_memory.get_last_message(session_id))

    print("\nSession Exists:")

    print(conversation_memory.session_exists(session_id))
