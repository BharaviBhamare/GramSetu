
"""
=========================================
GRAMSETU AI - TOOL ROUTER
=========================================
Features:
1. Intent-based tool routing
2. Agriculture routing
3. Education routing
4. Health routing
5. Weather routing
6. General query routing
7. Marathi, Hindi and English support
8. Unknown query handling
9. Multiple testing examples
"""

class ToolRouter:

    def __init__(self):

        # Available tools and their supported intents
        self.tool_mapping = {

            "agriculture": {
                "tool": "agriculture_module",
                "description": "Handles agriculture-related queries"
            },

            "education": {
                "tool": "education_module",
                "description": "Handles education-related queries"
            },

            "health": {
                "tool": "health_module",
                "description": "Handles general health information"
            },

            "weather": {
                "tool": "weather_module",
                "description": "Handles weather-related queries"
            },

            "general_knowledge": {
                "tool": "general_ai_module",
                "description": "Handles general knowledge queries"
            },

            "greeting": {
                "tool": "response_generator",
                "description": "Handles greetings"
            },

            "thanks": {
                "tool": "response_generator",
                "description": "Handles thank-you messages"
            },

            "goodbye": {
                "tool": "response_generator",
                "description": "Handles goodbye messages"
            },

            "help": {
                "tool": "response_generator",
                "description": "Handles help requests"
            },

            "identity": {
                "tool": "response_generator",
                "description": "Handles assistant identity queries"
            }
        }

        self.default_tool = {
            "tool": "general_ai_module",
            "description": "Handles unclassified queries"
        }

    # Route user query
    def route(self, query, intent_result):

        try:

            # Extract intent and language
            if isinstance(intent_result, dict):

                intent = intent_result.get(
                    "intent", "unknown"
                )

                language = intent_result.get(
                    "language", "en"
                )

                confidence = intent_result.get(
                    "intent_confidence", 0.0
                )

                topic = intent_result.get("topic")

            else:

                intent = getattr(
                    intent_result, "intent", "unknown"
                )

                language = getattr(
                    intent_result, "language", "en"
                )

                confidence = getattr(
                    intent_result, "confidence", 0.0
                )

                topic = None

            # Normalize values
            if hasattr(intent, "value"):
                intent = intent.value

            intent = str(intent).lower().strip()

            if topic:
                topic = str(topic).lower().strip()

            language = str(language).lower().strip()

            # Select appropriate route
            selected_intent = intent

            # Use detected topic when intent is generic
            generic_intents = [
                "unknown",
                "general_query",
                "general",
                "general_intent",
                "other"
            ]

            if intent in generic_intents and topic in self.tool_mapping:
                selected_intent = topic

            # Find matching tool
            tool_info = self.tool_mapping.get(
                selected_intent,
                self.default_tool
            )

            return {

                "success": True,

                "original_message": query,

                "language": language,

                "intent": intent,

                "selected_route": selected_intent,

                "tool_name": tool_info["tool"],

                "description": tool_info["description"],

                "confidence": confidence,

                "route_status": "success"

            }

        except Exception as error:

            return {

                "success": False,

                "original_message": query,

                "tool_name": "general_ai_module",

                "route_status": "failed",

                "error": str(error)

            }

    # Get all available tools
    def get_available_tools(self):

        return {

            "success": True,

            "total_tools": len(self.tool_mapping),

            "tools": list(self.tool_mapping.keys())

        }


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    router = ToolRouter()

    test_cases = [

        {
            "query": "मला शेतीची माहिती पाहिजे",
            "intent": "agriculture",
            "language": "mr"
        },

        {
            "query": "मुझे खेती की जानकारी चाहिए",
            "intent": "agriculture",
            "language": "hi"
        },

        {
            "query": "Tell me about farming",
            "intent": "agriculture",
            "language": "en"
        },

        {
            "query": "मला अभ्यासात मदत पाहिजे",
            "intent": "education",
            "language": "mr"
        },

        {
            "query": "मुझे स्वास्थ्य की जानकारी चाहिए",
            "intent": "health",
            "language": "hi"
        },

        {
            "query": "What is the weather today?",
            "intent": "weather",
            "language": "en"
        },

        {
            "query": "Hello GramSetu",
            "intent": "greeting",
            "language": "en"
        },

        {
            "query": "मला सामान्य माहिती पाहिजे",
            "intent": "general_knowledge",
            "language": "mr"
        },

        {
            "query": "मला काहीतरी नवीन जाणून घ्यायचे आहे",
            "intent": "unknown",
            "language": "mr"
        },

        {
            "query": "मला कापसाची माहिती पाहिजे",
            "intent": "general_query",
            "language": "mr",
            "topic": "agriculture"
        }

    ]

    print("\n======================================")
    print("GRAMSETU AI - TOOL ROUTER TEST")
    print("======================================")

    for index, test in enumerate(test_cases, start=1):

        intent_result = {

            "intent": test["intent"],

            "language": test["language"],

            "intent_confidence": 0.95,

            "topic": test.get("topic")

        }

        result = router.route(
            test["query"],
            intent_result
        )

        print(f"\nTEST CASE {index}")
        print("--------------------------------------")

        print("USER:", result["original_message"])

        print("LANGUAGE:", result["language"])

        print("INTENT:", result["intent"])

        print("SELECTED ROUTE:", result["selected_route"])

        print("TOOL NAME:", result["tool_name"])

        print("STATUS:", result["route_status"])

        print("SUCCESS:", result["success"])

    # Display available tools
    print("\n======================================")
    print("AVAILABLE TOOLS")
    print("======================================")

    tools = router.get_available_tools()

    print("TOTAL TOOLS:", tools["total_tools"])

    for tool in tools["tools"]:
        print("-", tool)

    print("\n======================================")
    print("ALL TEST CASES COMPLETED")
    print("======================================")
