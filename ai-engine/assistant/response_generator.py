
"""
=========================================
GRAMSETU AI - ADVANCED RESPONSE GENERATOR
=========================================
Features:
1. Marathi, Hindi and English responses
2. Multiple query categories
3. Keyword-based topic identification
4. Intent-based response generation
5. Unknown query handling
6. Multiple testing examples
"""

class ResponseGenerator:

    def __init__(self):

        # Supported languages and responses
        self.responses = {

            "en": {
                "greeting": "Hello! Welcome to GramSetu AI. How can I help you today?",
                "thanks": "You're welcome! Feel free to ask me anything.",
                "goodbye": "Goodbye! Have a wonderful day.",
                "help": "I can help you with agriculture, education, health information, weather-related queries and general knowledge.",
                "agriculture": "Sure! I can help you with agriculture-related information. Please tell me about your crop, soil, or farming problem.",
                "education": "Sure! I can help you with educational topics, study materials, explanations and learning resources.",
                "health": "I can provide general health information. For diagnosis or treatment, please consult a qualified healthcare professional.",
                "weather": "I can help with weather-related questions. Please specify your location and what weather information you need.",
                "general_knowledge": "That's an interesting question! Please provide a little more detail so I can help you accurately.",
                "identity": "I am GramSetu AI, a multilingual AI assistant designed to help users with different types of queries.",
                "government_scheme": "I can help you explore government schemes, eligibility rules, and required documents based on verified GramSetu records. Please ask about a specific scheme or describe your situation.",
                "unknown": "I'm sorry, I couldn't understand your question. Could you please explain it in more detail?"
            },

            "mr": {
                "greeting": "नमस्कार! GramSetu AI मध्ये आपले स्वागत आहे. मी आपली काय मदत करू शकतो?",
                "thanks": "तुमचे स्वागत आहे! तुम्हाला आणखी काही मदत हवी असल्यास नक्की विचारा.",
                "goodbye": "पुन्हा भेटूया! तुमचा दिवस शुभ जावो.",
                "help": "मी तुम्हाला शेती, शिक्षण, आरोग्यविषयक सामान्य माहिती, हवामान आणि सामान्य ज्ञान याबाबत मदत करू शकतो.",
                "agriculture": "नक्कीच! मी तुम्हाला शेतीविषयक माहिती देऊ शकतो. कृपया तुमचे पीक, माती किंवा शेतीची समस्या सांगा.",
                "education": "नक्कीच! मी तुम्हाला अभ्यास, शैक्षणिक विषय, नोट्स आणि विविध संकल्पना समजावून सांगण्यात मदत करू शकतो.",
                "health": "मी तुम्हाला आरोग्यविषयक सामान्य माहिती देऊ शकतो. निदान किंवा उपचारांसाठी पात्र आरोग्यतज्ज्ञांचा सल्ला घ्या.",
                "weather": "मी तुम्हाला हवामानासंबंधी प्रश्नांमध्ये मदत करू शकतो. कृपया तुमचे ठिकाण सांगा.",
                "general_knowledge": "हा एक चांगला प्रश्न आहे! कृपया थोडी अधिक माहिती द्या, म्हणजे मी तुम्हाला योग्य उत्तर देऊ शकेन.",
                "identity": "मी GramSetu AI आहे. मी विविध प्रकारच्या प्रश्नांसाठी मदत करणारा बहुभाषिक AI Assistant आहे.",
                "government_scheme": "मी तुम्हाला उपलब्ध शासकीय योजना, पात्रता अटी आणि आवश्यक कागदपत्रांबद्दल मार्गदर्शन करू शकतो. कृपया विशिष्ट योजनेचे नाव किंवा तुमची गरज सांगा.",
                "unknown": "माफ करा, मला तुमचा प्रश्न समजला नाही. कृपया थोडा अधिक स्पष्ट करून सांगा."
            },

            "hi": {
                "greeting": "नमस्ते! GramSetu AI में आपका स्वागत है। मैं आपकी क्या मदद कर सकता हूँ?",
                "thanks": "आपका स्वागत है! अगर आपको और मदद चाहिए तो बेझिझक पूछिए।",
                "goodbye": "फिर मिलेंगे! आपका दिन शुभ हो।",
                "help": "मैं कृषि, शिक्षा, स्वास्थ्य संबंधी सामान्य जानकारी, मौसम और सामान्य ज्ञान में मदद कर सकता हूँ।",
                "agriculture": "ज़रूर! मैं कृषि संबंधी जानकारी में आपकी मदद कर सकता हूँ। कृपया अपनी फसल, मिट्टी या खेती की समस्या बताएं।",
                "education": "ज़रूर! मैं पढ़ाई, शैक्षणिक विषयों, नोट्स और कठिन अवधारणाओं को समझने में मदद कर सकता हूँ।",
                "health": "मैं सामान्य स्वास्थ्य जानकारी दे सकता हूँ। निदान या उपचार के लिए योग्य स्वास्थ्य विशेषज्ञ से सलाह लें।",
                "weather": "मैं मौसम से संबंधित सवालों में मदद कर सकता हूँ। कृपया अपना स्थान बताएं।",
                "general_knowledge": "यह एक अच्छा सवाल है! कृपया थोड़ी और जानकारी दें ताकि मैं सही उत्तर दे सकूँ।",
                "identity": "मैं GramSetu AI हूँ। मैं अलग-अलग प्रकार के सवालों में मदद करने वाला एक बहुभाषी AI Assistant हूँ।",
                "government_scheme": "मैं उपलब्ध सरकारी योजनाओं, पात्रता शर्तों और आवश्यक दस्तावेज़ों के बारे में मार्गदर्शन कर सकता हूँ। कृपया किसी विशेष योजना का नाम या अपनी आवश्यकता बताएं।",
                "unknown": "माफ़ कीजिए, मैं आपका प्रश्न समझ नहीं पाया। कृपया थोड़ा विस्तार से बताएं।"
            }
        }

        # Keyword-based topic identification
        self.keywords = {

            "agriculture": [
                "शेती", "शेतकरी", "पीक", "पिक", "खत",
                "माती", "सिंचन", "शेतीची", "कृषि",
                "खेती", "किसान", "फसल", "खाद",
                "मिट्टी", "सिंचाई", "agriculture",
                "farming", "farmer", "crop", "soil",
                "fertilizer", "irrigation"
            ],

            "education": [
                "अभ्यास", "शिक्षण", "शाळा", "कॉलेज",
                "परीक्षा", "अभ्यासक्रम", "शिकणे",
                "पढ़ाई", "शिक्षा", "स्कूल", "कॉलेज",
                "परीक्षा", "पाठ्यक्रम", "education",
                "study", "exam", "school", "college",
                "learning", "syllabus"
            ],

            "health": [
                "आरोग्य", "तब्येत", "आजार", "औषध",
                "उपचार", "स्वास्थ्य", "बीमारी",
                "दवा", "इलाज", "health", "medicine",
                "disease", "treatment"
            ],

            "weather": [
                "हवामान", "पाऊस", "तापमान", "वातावरण",
                "मौसम", "बारिश", "तापमान",
                "weather", "rain", "temperature",
                "forecast"
            ],

            "identity": [
                "तू कोण", "तुम कौन", "who are you",
                "तुझे नाव", "तुम्हारा नाम",
                "your name", "तू काय आहेस",
                "who is gramsetu"
            ]
        }

    def detect_topic(self, query):

        query = query.lower().strip()

        for topic, words in self.keywords.items():

            for word in words:

                if word in query:
                    return topic

        return None

    def generate(self, query, intent_result, language=None):

        try:

            if isinstance(intent_result, dict):

                intent = intent_result.get("intent", "unknown")

                detected_language = intent_result.get(
                    "language", "en"
                )

                confidence = intent_result.get(
                    "intent_confidence", 0.0
                )

            else:

                intent = getattr(
                    intent_result, "intent", "unknown"
                )

                detected_language = getattr(
                    intent_result, "language", "en"
                )

                confidence = getattr(
                    intent_result, "confidence", 0.0
                )

            # Select language
            language = (
                language or detected_language or "en"
            ).lower().strip()

            if language not in self.responses:
                language = "en"

            # Normalize intent
            if hasattr(intent, "value"):
                intent = intent.value

            intent = str(intent).lower().strip()

            # Detect topic from query
            topic = self.detect_topic(query)

            # Topic keywords can improve generic intent results
            if topic and intent in [
                "unknown",
                "general_query",
                "general",
                "general_intent",
                "other"
            ]:
                intent = topic

            # Select response
            response = self.responses[language].get(
                intent,
                self.responses[language]["unknown"]
            )

            return {
                "success": True,
                "original_message": query,
                "language": language,
                "intent": intent,
                "topic": topic,
                "confidence": confidence,
                "response": response
            }

        except Exception as error:

            return {
                "success": False,
                "original_message": query,
                "response": "Something went wrong.",
                "error": str(error)
            }


# Standalone function
def generate_response(query, intent_result, language=None):

    generator = ResponseGenerator()

    return generator.generate(
        query,
        intent_result,
        language
    )


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    generator = ResponseGenerator()

    test_cases = [

        {
            "query": "Hello GramSetu",
            "intent": "greeting",
            "language": "en"
        },

        {
            "query": "मला शेतीची माहिती पाहिजे",
            "intent": "general_query",
            "language": "mr"
        },

        {
            "query": "मुझे खेती के बारे में जानकारी चाहिए",
            "intent": "general_query",
            "language": "hi"
        },

        {
            "query": "Tell me about farming",
            "intent": "agriculture",
            "language": "en"
        },

        {
            "query": "मला अभ्यासासाठी मदत पाहिजे",
            "intent": "general_query",
            "language": "mr"
        },

        {
            "query": "मुझे पढ़ाई में मदद चाहिए",
            "intent": "general_query",
            "language": "hi"
        },

        {
            "query": "What is health education?",
            "intent": "general_query",
            "language": "en"
        },

        {
            "query": "आज हवामान कसे आहे?",
            "intent": "general_query",
            "language": "mr"
        },

        {
            "query": "Who are you?",
            "intent": "general_query",
            "language": "en"
        },

        {
            "query": "Thank you",
            "intent": "thanks",
            "language": "en"
        },

        {
            "query": "मला दुसरी माहिती पाहिजे",
            "intent": "general_query",
            "language": "mr"
        },

        {
            "query": "Goodbye",
            "intent": "goodbye",
            "language": "en"
        }
    ]

    print("\n======================================")
    print("GRAMSETU AI - RESPONSE GENERATOR TEST")
    print("======================================")

    for index, test in enumerate(test_cases, start=1):

        intent_result = {
            "intent": test["intent"],
            "language": test["language"],
            "intent_confidence": 0.95
        }

        result = generator.generate(
            test["query"],
            intent_result
        )

        print(f"\nTEST CASE {index}")
        print("-" * 40)

        print("USER:", result["original_message"])
        print("LANGUAGE:", result["language"])
        print("INTENT:", result["intent"])
        print("TOPIC:", result["topic"])
        print("AI RESPONSE:", result["response"])
        print("SUCCESS:", result["success"])

    print("\n======================================")
    print("ALL TEST CASES COMPLETED")
    print("======================================")
