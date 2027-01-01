"""
GRAMSETU AI - USER QUERY HANDLER
Complete Corrected Version
Languages: Marathi, Hindi, English
"""

import re
from datetime import datetime



# --------------------------------------------------
# OPTIONAL MODULE IMPORTS
# --------------------------------------------------

try:
    from .intent_detection import analyze_message
except ImportError:
    try:
        from .intent_detection import detect_intent as analyze_message
    except ImportError:
        try:
            from intent_detection import analyze_message
        except ImportError:
            try:
                from intent_detection import detect_intent as analyze_message
            except ImportError:
                analyze_message = None

try:
    from .conversation_memory import ConversationMemory
except ImportError:
    try:
        from conversation_memory import ConversationMemory
    except ImportError:
        ConversationMemory = None

try:
    from .response_generator import ResponseGenerator
except ImportError:
    try:
        from response_generator import ResponseGenerator
    except ImportError:
        ResponseGenerator = None

try:
    from .tool_router import ToolRouter
except ImportError:
    try:
        from tool_router import ToolRouter
    except ImportError:
        ToolRouter = None



# --------------------------------------------------
# USER QUERY HANDLER
# --------------------------------------------------

class UserQueryHandler:

    def __init__(self):
        self.conversations = {}
        self.memory = None
        self.response_generator = None
        self.tool_router = None

        if ConversationMemory:
            try:
                self.memory = ConversationMemory()
            except Exception:
                self.memory = None

        if ResponseGenerator:
            try:
                self.response_generator = ResponseGenerator()
            except Exception:
                self.response_generator = None

        if ToolRouter:
            try:
                self.tool_router = ToolRouter()
            except Exception:
                self.tool_router = None

    # --------------------------------------------------
    # NORMALIZE RESULTS
    # --------------------------------------------------

    @staticmethod
    def normalize(data):

        if isinstance(data, dict):
            return data

        if isinstance(data, list):
            for item in reversed(data):
                if isinstance(item, dict):
                    return item
            return {}

        if hasattr(data, "__dict__"):
            return vars(data)

        return {}

    # --------------------------------------------------
    # LANGUAGE DETECTION
    # --------------------------------------------------

    @staticmethod
    def detect_language(query):

        if not re.search(r'[\u0900-\u097F]', query):
            return "en"

        marathi_words = [
            "मला", "आहे", "पाहिजे", "कसे", "काय",
            "शेती", "माहिती", "माझे", "करा",
            "सांगा", "धन्यवाद", "नमस्कार",
            "कापूस", "हवामान", "पाऊस"
        ]

        if any(word in query for word in marathi_words):
            return "mr"

        return "hi"

    # --------------------------------------------------
    # INTENT DETECTION
    # --------------------------------------------------

    @staticmethod
    def fallback_intent(query):

        q = query.lower()

        # Greeting
        if any(x in q for x in [
            "hello", "hi", "hey", "नमस्कार",
            "हॅलो", "नमस्ते"
        ]):
            return "greeting"

        # Thanks
        if any(x in q for x in [
            "thank", "धन्यवाद", "शुक्रिया"
        ]):
            return "thanks"

        # Goodbye
        if any(x in q for x in [
            "bye", "goodbye", "बाय"
        ]):
            return "goodbye"

        # Weather
        if any(x in q for x in [
            "हवामान", "पाऊस", "तापमान",
            "मौसम", "बारिश", "तापमान",
            "weather", "rain", "temperature"
        ]):
            return "weather"

        # Education
        if any(x in q for x in [
            "अभ्यास", "शिक्षण", "परीक्षा",
            "पढ़ाई", "पढाई", "मदद",
            "मुझे पढ़", "study", "education",
            "exam", "homework", "school"
        ]):
            return "education"

        # Government scheme (check BEFORE generic agriculture/education keywords)
        if any(x in q for x in [
            "government scheme", "government schemes", "scheme", "schemes",
            "yojana", "pm kisan", "pm-kisan", "ladki bahin", "lek ladki",
            "सरकारी योजना", "शासकीय योजना", "योजना", "अनुदान", "सरकारी मदत",
        ]):
            return "government_scheme"

        # Agriculture
        if any(x in q for x in [
            "शेती", "पीक", "कापूस", "कापस",
            "कपास", "सोयाबीन", "गहू",
            "farm", "farming", "agriculture",
            "crop", "cotton", "soybean", "wheat"
        ]):
            return "agriculture"

        # Identity
        if any(x in q for x in [
            "who are you", "तुम कौन",
            "तू कोण", "आप कौन"
        ]):
            return "identity"

        return "general_query"

    # --------------------------------------------------
    # TOPIC DETECTION
    # --------------------------------------------------

    @staticmethod
    def detect_topic(query, intent):

        q = query.lower()

        if intent == "agriculture":

            if any(x in q for x in [
                "कापूस", "कापस", "कपास", "cotton"
            ]):
                return "cotton"

            if any(x in q for x in [
                "सोयाबीन", "soybean"
            ]):
                return "soybean"

            if any(x in q for x in [
                "गहू", "wheat"
            ]):
                return "wheat"

            return "agriculture"

        if intent in [
            "weather", "education", "greeting",
            "thanks", "goodbye", "identity"
        ]:
            return intent

        return "general"

    # --------------------------------------------------
    # ANALYZE USER QUERY
    # --------------------------------------------------

    def analyze_query(self, query):

        language = self.detect_language(query)
        intent = self.fallback_intent(query)
        result = {}

        if analyze_message:

            try:
                raw_result = analyze_message(query)

                if isinstance(raw_result, tuple):
                    raw_result = (
                        raw_result[0] if raw_result else {}
                    )

                result = self.normalize(raw_result)

                detected_language = (
                    result.get("language")
                    or result.get("language_code")
                )

                if detected_language in ["mr", "hi", "en"]:
                    language = detected_language

                detected_intent = result.get("intent")

                if isinstance(detected_intent, str):
                    detected_intent = detected_intent.lower()

                    if intent == "general_query":
                        intent = detected_intent

            except Exception as error:
                print("Intent detection fallback:", error)

        topic = self.detect_topic(query, intent)

        return {
            "success": True,
            "language": language,
            "intent": intent,
            "topic": topic,
            "intent_confidence": result.get(
                "intent_confidence", 0.90
            ),
            "language_confidence": result.get(
                "language_confidence", 0.95
            )
        }

    # --------------------------------------------------
    # RESPONSE GENERATION
    # --------------------------------------------------

    def generate_response(self, query, analysis):

        language = analysis["language"]
        intent = analysis["intent"]
        topic = analysis["topic"]

        if self.response_generator:

            try:
                if hasattr(self.response_generator, "generate"):
                    raw = self.response_generator.generate(
                        query,
                        analysis,
                        language
                    )

                elif hasattr(
                    self.response_generator,
                    "generate_response"
                ):
                    raw = self.response_generator.generate_response(
                        language,
                        intent,
                        query,
                        context={}
                    )

                else:
                    raw = None

                if isinstance(raw, str) and raw.strip():
                    return raw

                if isinstance(raw, dict):
                    response = (
                        raw.get("response")
                        or raw.get("ai_response")
                    )

                    if isinstance(response, str) and response.strip():
                        return response

                if isinstance(raw, list):
                    for item in reversed(raw):
                        if isinstance(item, str) and item.strip():
                            return item

                        if isinstance(item, dict):
                            response = (
                                item.get("response")
                                or item.get("ai_response")
                            )

                            if response:
                                return response

            except Exception as error:
                print("Response generator fallback:", error)

        responses = {

            "mr": {
                "greeting":
                    "नमस्कार! मी GramSetu AI आहे. आज मी तुमची कशी मदत करू?",

                "thanks":
                    "तुमचे स्वागत आहे! GramSetu AI वापरल्याबद्दल धन्यवाद.",

                "goodbye":
                    "धन्यवाद! पुन्हा भेटूया. तुमचा दिवस चांगला जावो!",

                "government_scheme":
                    "मी तुम्हाला उपलब्ध शासकीय योजना, पात्रता अटी आणि आवश्यक कागदपत्रांबद्दल मार्गदर्शन करू शकतो. कृपया विशिष्ट योजनेचे नाव किंवा तुमची गरज सांगा.",

                "agriculture":
                    "नक्कीच! मी तुम्हाला शेतीविषयक माहिती देऊ शकतो. तुम्हाला कोणत्या पिकाची माहिती हवी आहे?",

                "weather":
                    "मी तुम्हाला हवामानाविषयी मदत करू शकतो. कृपया तुमचे गाव किंवा जिल्हा सांगा.",

                "education":
                    "नक्कीच! मी तुम्हाला अभ्यासात मदत करू शकतो. कोणत्या विषयात मदत हवी आहे?",

                "identity":
                    "मी GramSetu AI आहे. मी शेती, हवामान, शिक्षण आणि सामान्य प्रश्नांबाबत मदत करतो.",

                "general_query":
                    "कृपया तुमचा प्रश्न थोडा स्पष्ट सांगा. मी तुम्हाला मदत करण्याचा प्रयत्न करेन."
            },

            "hi": {
                "greeting":
                    "नमस्ते! मैं GramSetu AI हूँ। मैं आपकी कैसे मदद कर सकता हूँ?",

                "thanks":
                    "आपका स्वागत है! धन्यवाद।",

                "goodbye":
                    "धन्यवाद! फिर मिलेंगे।",

                "government_scheme":
                    "मैं उपलब्ध सरकारी योजनाओं, पात्रता शर्तों और आवश्यक दस्तावेज़ों के बारे में मार्गदर्शन कर सकता हूँ। कृपया किसी विशेष योजना का नाम या अपनी आवश्यकता बताएं।",

                "agriculture":
                    "बिल्कुल! मैं आपको खेती की जानकारी दे सकता हूँ। आपको किस फसल की जानकारी चाहिए?",

                "weather":
                    "मैं मौसम की जानकारी में मदद कर सकता हूँ। कृपया अपना गाँव या जिला बताएं।",

                "education":
                    "बिल्कुल! मैं आपकी पढ़ाई में मदद कर सकता हूँ। आपको किस विषय में सहायता चाहिए?",

                "identity":
                    "मैं GramSetu AI हूँ। मैं खेती, मौसम और शिक्षा से जुड़े सवालों में मदद करता हूँ।",

                "general_query":
                    "कृपया अपना सवाल थोड़ा विस्तार से बताएं।"
            },

            "en": {
                "greeting":
                    "Hello! Welcome to GramSetu AI. How can I help you today?",

                "thanks":
                    "You're welcome! Thank you for using GramSetu AI.",

                "goodbye":
                    "Goodbye! Have a wonderful day.",

                "government_scheme":
                    "I can help you explore government schemes, eligibility rules, and required documents based on available GramSetu records. Please ask about a specific scheme or describe your situation.",

                "agriculture":
                    "Sure! I can help you with farming information. Which crop would you like to know about?",

                "weather":
                    "I can help you with weather-related questions. Please tell me your village or district.",

                "education":
                    "Of course! I can help you with your studies. Which subject do you need help with?",

                "identity":
                    "I am GramSetu AI, an AI assistant designed to help with agriculture, weather, education and general queries.",

                "general_query":
                    "Please explain your question in a little more detail so I can help you."
            }
        }

        if topic == "cotton":

            cotton_responses = {
                "mr":
                    "कापूस पिकासाठी योग्य जमीन, सुधारित बियाणे, योग्य पेरणीची वेळ, खत व्यवस्थापन आणि कीड नियंत्रण महत्त्वाचे आहे. तुम्हाला कापूस लागवडीबद्दल कोणती माहिती हवी आहे?",

                "hi":
                    "कपास की खेती के लिए सही मिट्टी, अच्छे बीज, सही बुवाई का समय और कीट नियंत्रण महत्वपूर्ण हैं।",

                "en":
                    "Cotton cultivation requires suitable soil, quality seeds, proper sowing time, nutrient management and pest control."
            }

            return cotton_responses.get(language, cotton_responses["en"])

        lang_responses = responses.get(language, responses["en"])

        return lang_responses.get(
            intent,
            lang_responses["general_query"]
        )

    # --------------------------------------------------
    # TOOL ROUTING
    # --------------------------------------------------

    def route_tool(self, query, analysis):

        if self.tool_router:

            try:
                if hasattr(self.tool_router, "route"):

                    raw = self.tool_router.route(
                        query,
                        analysis
                    )

                    route = self.normalize(raw)

                    return {
                        "selected_tool": (
                            route.get("tool_name")
                            or route.get("selected_route")
                            or "general_assistant"
                        ),
                        "selected_route": route.get(
                            "selected_route", analysis["intent"]
                        ),
                        "description": route.get(
                            "description", "General assistant"
                        ),
                        "confidence": route.get(
                            "confidence", 0.90
                        )
                    }

            except Exception as error:
                print("Tool router fallback:", error)

        tool_mapping = {
            "agriculture": "agriculture_module",
            "weather": "weather_module",
            "education": "education_module",
            "greeting": "response_generator",
            "thanks": "response_generator",
            "goodbye": "response_generator",
            "identity": "general_ai_module",
            "general_query": "general_ai_module"
        }

        intent = analysis["intent"]

        return {
            "selected_tool": tool_mapping.get(
                intent, "general_ai_module"
            ),
            "selected_route": intent,
            "description": intent.replace("_", " ").title(),
            "confidence": 0.90
        }

    # --------------------------------------------------
    # FOLLOW-UP QUESTIONS
    # --------------------------------------------------

    def generate_followups(self, query, analysis):

        language = analysis["language"]
        intent = analysis["intent"]

        followups = {

            "mr": {
                "agriculture": [
                    "तुम्हाला कोणत्या पिकाची माहिती हवी आहे?",
                    "तुम्हाला खत व्यवस्थापन जाणून घ्यायचे आहे का?",
                    "तुमच्या पिकावर कोणता रोग किंवा कीड आहे?"
                ],
                "weather": [
                    "तुमचे गाव कोणते आहे?",
                    "तुम्हाला आजचे हवामान जाणून घ्यायचे आहे का?",
                    "तुम्हाला पावसाचा अंदाज हवा आहे का?"
                ],
                "education": [
                    "तुमचा विषय कोणता आहे?",
                    "कोणत्या टॉपिकमध्ये मदत हवी आहे?",
                    "तुम्हाला नोट्स हव्या आहेत का?"
                ]
            },

            "hi": {
                "agriculture": [
                    "आपको किस फसल की जानकारी चाहिए?",
                    "क्या आपको खाद प्रबंधन की जानकारी चाहिए?",
                    "क्या आपकी फसल में कोई बीमारी है?"
                ],
                "weather": [
                    "आपका गाँव कौन सा है?",
                    "क्या आपको आज का मौसम जानना है?",
                    "क्या आपको बारिश का अनुमान चाहिए?"
                ],
                "education": [
                    "आपका विषय कौन सा है?",
                    "किस टॉपिक में मदद चाहिए?",
                    "क्या आपको नोट्स चाहिए?"
                ]
            },

            "en": {
                "agriculture": [
                    "Which crop are you growing?",
                    "Would you like fertilizer management information?",
                    "Are you facing any crop disease or pest problem?"
                ],
                "weather": [
                    "Which village or district are you in?",
                    "Would you like today's weather forecast?",
                    "Would you like rainfall information?"
                ],
                "education": [
                    "Which subject are you studying?",
                    "Which topic do you need help with?",
                    "Would you like study notes?"
                ]
            }
        }

        language_questions = followups.get(
            language,
            followups["en"]
        )

        return language_questions.get(intent, [])

    # --------------------------------------------------
    # SAVE CONVERSATION
    # --------------------------------------------------

    def save_message(self, user_id, role, message):

        entry = {
            "role": role,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }

        if self.memory:

            try:
                self.memory.add_message(
                    user_id,
                    role,
                    message
                )
                return

            except Exception as error:
                print("Memory fallback:", error)

        self.conversations.setdefault(
            user_id, []
        ).append(entry)

    # --------------------------------------------------
    # GET CONVERSATION
    # --------------------------------------------------

    def get_conversation(self, user_id):

        if self.memory:

            try:
                if hasattr(self.memory, "get_history"):
                    raw = self.memory.get_history(user_id)

                elif hasattr(self.memory, "get_recent_history"):
                    raw = self.memory.get_recent_history(user_id)

                else:
                    raw = None

                if isinstance(raw, list):
                    messages = raw

                elif isinstance(raw, dict):
                    messages = raw.get(
                        "history",
                        raw.get("messages", [])
                    )

                else:
                    messages = []

                if isinstance(messages, list):
                    return {
                        "user_id": user_id,
                        "total_messages": len(messages),
                        "history": messages
                    }

            except Exception as error:
                print("History fallback:", error)

        messages = self.conversations.get(user_id, [])

        return {
            "user_id": user_id,
            "total_messages": len(messages),
            "history": messages
        }

    # --------------------------------------------------
    # CLEAR CONVERSATION
    # --------------------------------------------------

    def clear_conversation(self, user_id):

        self.conversations.pop(user_id, None)

        if self.memory:

            try:
                if hasattr(self.memory, "clear_history"):
                    self.memory.clear_history(user_id)

                elif hasattr(self.memory, "clear_conversation"):
                    self.memory.clear_conversation(user_id)

            except Exception as error:
                print("Clear memory error:", error)

        return {
            "success": True,
            "user_id": user_id,
            "message": "Conversation cleared successfully."
        }

    # --------------------------------------------------
    # MAIN QUERY HANDLER
    # --------------------------------------------------

    def handle_query(
        self,
        user_id,
        query,
        preferred_language=None,
        rag_result=None,
    ):

        try:
            if not isinstance(user_id, str) or not user_id.strip():
                raise ValueError("Valid user_id is required")

            if not isinstance(query, str) or not query.strip():
                raise ValueError("Query cannot be empty")

            query = query.strip()

            analysis = self.analyze_query(query)

            if preferred_language in ("en", "mr", "hi") and analysis["intent"] == "general_query":
                analysis["language"] = preferred_language
            elif preferred_language in ("en", "mr", "hi") and not re.search(r"[\u0900-\u097F]", query):
                # Honor UI language only when query has no explicit Devanagari override
                analysis["language"] = preferred_language

            routing = self.route_tool(
                query,
                analysis
            )

            citations = []
            provider = "rule_based"
            grounded = False

            if isinstance(rag_result, dict):
                if rag_result.get("success") is False:
                    return {
                        "success": False,
                        "user_id": user_id,
                        "user_query": query,
                        "language": analysis["language"],
                        "citations": rag_result.get("citations", []),
                        "provider": rag_result.get("provider"),
                        "error": rag_result.get(
                            "error",
                            "AI service is currently unavailable."
                        ),
                    }
                if rag_result.get("grounded") and rag_result.get("answer"):
                    ai_response = rag_result["answer"]
                    citations = rag_result.get("citations", [])
                    provider = rag_result.get("provider", "extractive_rag")
                    grounded = True
                else:
                    ai_response = self.generate_response(
                        query,
                        analysis
                    )
            else:
                ai_response = self.generate_response(
                    query,
                    analysis
                )

            followups = self.generate_followups(
                query,
                analysis
            )

            self.save_message(
                user_id,
                "user",
                query
            )

            self.save_message(
                user_id,
                "assistant",
                ai_response
            )

            conversation = self.get_conversation(user_id)

            return {
                "success": True,
                "user_id": user_id,
                "user_query": query,
                "language": analysis["language"],
                "language_name": {
                    "mr": "Marathi",
                    "hi": "Hindi",
                    "en": "English"
                }.get(analysis["language"], "English"),
                "language_confidence": analysis["language_confidence"],
                "intent": analysis["intent"],
                "intent_confidence": analysis["intent_confidence"],
                "topic": analysis["topic"],
                "selected_tool": routing["selected_tool"],
                "selected_route": routing["selected_route"],
                "tool_description": routing["description"],
                "tool_confidence": routing["confidence"],
                "ai_response": ai_response,
                "citations": citations,
                "provider": provider,
                "grounded": grounded,
                "follow_up_questions": followups,
                "conversation_messages": conversation["history"],
                "total_messages": conversation["total_messages"]
            }

        except Exception as error:

            print("USER QUERY HANDLER ERROR:", error)

            return {
                "success": False,
                "user_id": user_id,
                "user_query": query,
                "error": str(error)
            }


# --------------------------------------------------
# GLOBAL HANDLER INSTANCE
# --------------------------------------------------

user_query_handler = UserQueryHandler()


# --------------------------------------------------
# PUBLIC FUNCTIONS
# --------------------------------------------------

def handle_user_query(user_id, query, preferred_language=None, rag_result=None):

    return user_query_handler.handle_query(
        user_id,
        query,
        preferred_language=preferred_language,
        rag_result=rag_result,
    )


def get_conversation(user_id):

    return user_query_handler.get_conversation(user_id)


def clear_conversation(user_id):

    return user_query_handler.clear_conversation(user_id)


# --------------------------------------------------
# BUILT-IN TESTING
# --------------------------------------------------

if __name__ == "__main__":

    print("\n======================================")
    print("GRAMSETU AI - USER QUERY HANDLER TEST")
    print("======================================")

    test_cases = [
        ("user_001", "Hello GramSetu"),
        ("user_001", "मला शेतीची माहिती पाहिजे"),
        ("user_001", "मला कापसाची माहिती पाहिजे"),
        ("user_002", "मुझे पढ़ाई में मदद चाहिए"),
        ("user_002", "Tell me about farming"),
        ("user_003", "आज हवामान कसे आहे?"),
        ("user_003", "Thank you"),
        ("user_004", "Who are you?")
    ]

    for i, (user_id, query) in enumerate(test_cases, 1):

        print(f"\nTEST CASE {i}")
        print("--------------------------------------")

        result = handle_user_query(user_id, query)

        print("USER ID:", result.get("user_id"))
        print("USER QUERY:", result.get("user_query"))
        print("LANGUAGE:", result.get("language", ""))
        print("INTENT:", result.get("intent", ""))
        print("TOPIC:", result.get("topic", ""))
        print("SELECTED TOOL:", result.get("selected_tool", ""))
        print("AI RESPONSE:", result.get("ai_response", ""))
        print("FOLLOW-UP QUESTIONS:", result.get("follow_up_questions", []))
        print("TOTAL MESSAGES:", result.get("total_messages", 0))
        print("SUCCESS:", result.get("success"))

        if not result.get("success"):
            print("ERROR:", result.get("error"))

    print("\n======================================")
    print("CONVERSATION HISTORY TEST")
    print("======================================")

    history = get_conversation("user_001")

    print("TOTAL MESSAGES:", history["total_messages"])

    for message in history["history"]:

        if isinstance(message, dict):
            print(
                message.get("role", "unknown").upper(),
                ":",
                message.get("message", message.get("content", ""))
            )

    print("\n======================================")
    print("ALL TEST CASES COMPLETED")
    print("======================================")