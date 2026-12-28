
"""
=========================================
GRAMSETU AI - FOLLOW UP QUESTIONS
=========================================
Features:
1. Intent-based follow-up questions
2. Agriculture follow-ups
3. Education follow-ups
4. Health follow-ups
5. Weather follow-ups
6. Marathi, Hindi and English support
7. Multiple testing examples
"""

class FollowUpQuestions:

    def __init__(self):

        self.questions = {

            "en": {
                "agriculture": [
                    "Which crop do you want information about?",
                    "Do you need information about cultivation, fertilizers or pest control?",
                    "Are you facing any specific farming problem?"
                ],

                "education": [
                    "Which subject do you want to study?",
                    "Do you need notes, explanations or exam preparation?",
                    "Which topic would you like to understand?"
                ],

                "health": [
                    "What health topic would you like to know about?",
                    "Are you looking for general health information or prevention tips?"
                ],

                "weather": [
                    "Which location's weather would you like to know?",
                    "Are you interested in rainfall, temperature or weather forecasts?"
                ],

                "general_knowledge": [
                    "Could you provide more details about your question?",
                    "Would you like a simple explanation or a detailed answer?"
                ],

                "unknown": [
                    "Could you please explain your question in more detail?"
                ]
            },

            "mr": {
                "agriculture": [
                    "तुम्हाला कोणत्या पिकाची माहिती हवी आहे?",
                    "तुम्हाला लागवड, खत व्यवस्थापन की कीड नियंत्रण याबद्दल माहिती हवी आहे?",
                    "तुम्हाला शेतीमध्ये काही विशिष्ट समस्या येत आहे का?"
                ],

                "education": [
                    "तुम्हाला कोणत्या विषयाचा अभ्यास करायचा आहे?",
                    "तुम्हाला नोट्स, स्पष्टीकरण की परीक्षेची तयारी हवी आहे?",
                    "तुम्हाला कोणता विषय समजून घ्यायचा आहे?"
                ],

                "health": [
                    "तुम्हाला आरोग्याच्या कोणत्या विषयाबद्दल माहिती हवी आहे?",
                    "तुम्हाला सामान्य आरोग्य माहिती की प्रतिबंधात्मक उपाय जाणून घ्यायचे आहेत?"
                ],

                "weather": [
                    "तुम्हाला कोणत्या ठिकाणचे हवामान जाणून घ्यायचे आहे?",
                    "तुम्हाला पाऊस, तापमान की हवामानाचा अंदाज जाणून घ्यायचा आहे?"
                ],

                "general_knowledge": [
                    "कृपया तुमच्या प्रश्नाबद्दल थोडी अधिक माहिती द्या.",
                    "तुम्हाला सोप्या भाषेत स्पष्टीकरण हवे आहे की सविस्तर माहिती?"
                ],

                "unknown": [
                    "कृपया तुमचा प्रश्न थोडा अधिक स्पष्ट करून सांगा."
                ]
            },

            "hi": {
                "agriculture": [
                    "आप किस फसल के बारे में जानकारी चाहते हैं?",
                    "क्या आपको खेती, खाद प्रबंधन या कीट नियंत्रण की जानकारी चाहिए?",
                    "क्या आपको खेती में कोई विशेष समस्या आ रही है?"
                ],

                "education": [
                    "आप किस विषय की पढ़ाई करना चाहते हैं?",
                    "क्या आपको नोट्स, स्पष्टीकरण या परीक्षा की तैयारी चाहिए?",
                    "आप किस टॉपिक को समझना चाहते हैं?"
                ],

                "health": [
                    "आप स्वास्थ्य के किस विषय के बारे में जानना चाहते हैं?",
                    "क्या आपको सामान्य स्वास्थ्य जानकारी या बचाव के उपाय चाहिए?"
                ],

                "weather": [
                    "आप किस स्थान का मौसम जानना चाहते हैं?",
                    "क्या आप बारिश, तापमान या मौसम का पूर्वानुमान जानना चाहते हैं?"
                ],

                "general_knowledge": [
                    "कृपया अपने प्रश्न के बारे में थोड़ी और जानकारी दें।",
                    "क्या आपको आसान भाषा में समझाना है या विस्तार से जानकारी चाहिए?"
                ],

                "unknown": [
                    "कृपया अपना प्रश्न थोड़ा विस्तार से समझाएं।"
                ]
            }
        }

    # Generate follow-up questions
    def generate(self, intent, language="en"):

        try:

            language = language.lower().strip()
            intent = intent.lower().strip()

            if language not in self.questions:
                language = "en"

            follow_up = self.questions[language].get(
                intent,
                self.questions[language]["unknown"]
            )

            return {
                "success": True,
                "language": language,
                "intent": intent,
                "follow_up_questions": follow_up,
                "total_questions": len(follow_up)
            }

        except Exception as error:

            return {
                "success": False,
                "follow_up_questions": [],
                "error": str(error)
            }

    # Get only first follow-up question
    def get_next_question(self, intent, language="en"):

        result = self.generate(intent, language)

        if result["success"]:

            return result["follow_up_questions"][0]

        return None


# =========================================
# TESTING
# =========================================

if __name__ == "__main__":

    generator = FollowUpQuestions()

    test_cases = [

        {
            "intent": "agriculture",
            "language": "mr"
        },

        {
            "intent": "education",
            "language": "mr"
        },

        {
            "intent": "health",
            "language": "mr"
        },

        {
            "intent": "weather",
            "language": "mr"
        },

        {
            "intent": "agriculture",
            "language": "hi"
        },

        {
            "intent": "education",
            "language": "hi"
        },

        {
            "intent": "agriculture",
            "language": "en"
        },

        {
            "intent": "general_knowledge",
            "language": "en"
        },

        {
            "intent": "unknown",
            "language": "mr"
        }

    ]

    print("\n======================================")
    print("GRAMSETU AI - FOLLOW UP QUESTION TEST")
    print("======================================")

    for index, test in enumerate(test_cases, start=1):

        result = generator.generate(
            test["intent"],
            test["language"]
        )

        print(f"\nTEST CASE {index}")
        print("--------------------------------------")

        print("INTENT:", result["intent"])
        print("LANGUAGE:", result["language"])

        print("\nFOLLOW-UP QUESTIONS:")

        for number, question in enumerate(
            result["follow_up_questions"], start=1
        ):

            print(f"{number}. {question}")

        print("\nTOTAL QUESTIONS:", result["total_questions"])
        print("SUCCESS:", result["success"])

    print("\n======================================")
    print("ALL TEST CASES COMPLETED")
    print("======================================")
