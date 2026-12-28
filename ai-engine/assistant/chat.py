
"""
GRAMSETU AI - CHAT MODULE

Main chat interface for GramSetu AI Assistant.
Connects user messages with Assistant Orchestrator.
Supports Marathi, Hindi and English.
"""

try:
    from assistant_orchestrator import (
        process_user_request,
        get_user_history,
        clear_user_history,
        get_orchestrator_status
    )
except ImportError:
    from .assistant_orchestrator import (
        process_user_request,
        get_user_history,
        clear_user_history,
        get_orchestrator_status
    )


class GramSetuChat:

    def __init__(self):
        self.total_messages = 0
        self.successful_messages = 0
        self.failed_messages = 0

        print("GramSetu AI Chat Module Initialized")

    def send_message(self, user_id, message):

        if not user_id or not isinstance(user_id, str):
            return {
                "success": False,
                "error": "Valid user ID is required."
            }

        if not message or not isinstance(message, str):
            return {
                "success": False,
                "error": "Valid message is required."
            }

        message = message.strip()

        if not message:
            return {
                "success": False,
                "error": "Message cannot be empty."
            }

        self.total_messages += 1

        try:
            response = process_user_request(user_id, message)

            if isinstance(response, dict):
                success = response.get("success", True)

                if success:
                    self.successful_messages += 1
                else:
                    self.failed_messages += 1

                return response

            self.successful_messages += 1

            return {
                "success": True,
                "user_id": user_id,
                "user_message": message,
                "assistant_response": response
            }

        except Exception as error:

            self.failed_messages += 1

            return {
                "success": False,
                "user_id": user_id,
                "error": str(error)
            }

    def get_chat_history(self, user_id):

        try:
            return get_user_history(user_id)

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }

    def clear_chat(self, user_id):

        try:
            result = clear_user_history(user_id)

            return {
                "success": True,
                "user_id": user_id,
                "message": "Chat history cleared successfully.",
                "result": result
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }

    def get_status(self):

        try:
            return {
                "success": True,
                "module": "GramSetu AI Chat",
                "total_messages": self.total_messages,
                "successful_messages": self.successful_messages,
                "failed_messages": self.failed_messages,
                "orchestrator_status": get_orchestrator_status()
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error)
            }


# Global Chat Instance
gramsetu_chat = GramSetuChat()


# Public Functions

def send_chat_message(user_id, message):
    return gramsetu_chat.send_message(user_id, message)


def get_chat_history(user_id):
    return gramsetu_chat.get_chat_history(user_id)


def clear_chat_history(user_id):
    return gramsetu_chat.clear_chat(user_id)


def get_chat_status():
    return gramsetu_chat.get_status()


# TESTING

if __name__ == "__main__":

    print("\n======================================")
    print("GRAMSETU AI - CHAT MODULE TEST")
    print("======================================")

    test_cases = [
        ("user_001", "Hello GramSetu"),
        ("user_002", "मला शेतीची माहिती पाहिजे"),
        ("user_003", "मुझे खेती की जानकारी चाहिए"),
        ("user_004", "Tell me about cotton farming"),
        ("user_005", "आजचे हवामान कसे आहे?")
    ]

    for index, (user_id, message) in enumerate(test_cases, 1):

        print(f"\nTEST CASE {index}")
        print("--------------------------------------")
        print("USER ID:", user_id)
        print("USER MESSAGE:", message)

        result = send_chat_message(user_id, message)

        print("CHAT RESPONSE:")
        print(result)
        print("SUCCESS:", result.get("success", False))

    print("\n======================================")
    print("CHAT MODULE STATUS")
    print("======================================")

    print(get_chat_status())

    print("\n======================================")
    print("CHAT HISTORY TEST")
    print("======================================")

    print(get_chat_history("user_001"))

    print("\nCHAT MODULE TEST COMPLETED")
