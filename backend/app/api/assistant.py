"""
GramSetu Backend - AI Assistant, RAG & Problem-Based Scheme Discovery API

Connects existing ai-engine/assistant/, ai-engine/rag/, and
ai-engine/scheme_intelligence/ with PostgreSQL (AIConversation, AIMessage,
Scheme, SchemeRule, SchemeSource, SchemeDocumentRequirement,
SchemeApplicationChecklist, CitizenProfile).

Supports English, Marathi, and Hindi (including mixed-script/informal phrasing).
Never invents scheme details, benefits, eligibility rules, or official links.
"""

from datetime import datetime, timezone
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from app.api.auth import get_current_user
from app.core.database import get_db
from app.core.security import decode_access_token
from app.services.monitoring import monitor
from app.services.scheme_adapter import citizen_profile_to_dict, load_scheme_bundle
from assistant.assistant_orchestrator import process_user_request
from database.models.ai_conversation import AIConversation
from database.models.ai_message import AIMessage
from database.models.citizen_profile import CitizenProfile
from database.models.user import User
from rag import index_raw_text, run_rag_query, vector_store
from scheme_intelligence.eligibility_engine import evaluate_eligibility
from scheme_intelligence.life_event_detection import detect_life_events


router = APIRouter()
optional_bearer = HTTPBearer(auto_error=False)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    language: Optional[str] = Field(default=None, pattern="^(en|mr|hi)$")
    conversation_id: Optional[UUID] = None
    use_rag: bool = True


_MULTILINGUAL_SEARCH_TAGS = {
    "IN-PM-KISAN": "किसान खेती कृषि शेतकरी शेती farmer agriculture crop landholding PM-KISAN",
    "MH-LADKI-BAHIN": "महिला लाडकी बहीण लड़की बहिन women woman mother wife sister Maharashtra DBT financial",
    "MH-LEK-LADKI": "मुलगी मुली लेक लाडकी बालिका बेटी लड़की daughter girl child education school Maharashtra",
}

# Stopwords excluded from direct keyword overlap so generic words like "government"
# never leak unrelated schemes when a specific missing domain is requested.
_SEARCH_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "have", "need", "want",
    "looking", "help", "can", "get", "are", "there", "any", "government", "scheme",
    "schemes", "yojana", "india", "support", "assistance", "please", "about", "info",
    "information", "tell", "give", "show", "find", "my", "our", "me", "for", "building",
    "सरकारी", "शासकीय", "योजना", "मदत", "माहिती", "पाहिजे", "हवी", "हवे", "आहे", "आहेत",
    "मला", "माझ्या", "साठी", "आणि", "सहायता", "चाहिए", "मुझे", "मेरे", "लिए", "है", "हैं",
}

_INDIAN_STATES = {
    "maharashtra": ["maharashtra", "महाराष्ट्र", "महाराष्ट्रात", "महाराष्ट्राचा", "महाराष्ट्राची"],
    "gujarat": ["gujarat", "गुजरात"],
    "karnataka": ["karnataka", "कर्नाटक"],
    "madhya pradesh": ["madhya pradesh", "मध्य प्रदेश"],
    "uttar pradesh": ["uttar pradesh", "उत्तर प्रदेश"],
    "rajasthan": ["rajasthan", "राजस्थान"],
    "bihar": ["bihar", "बिहार"],
    "tamil nadu": ["tamil nadu", "तमिलनाडु"],
    "telangana": ["telangana", "तेलंगाना"],
    "west bengal": ["west bengal", "पश्चिम बंगाल"],
    "punjab": ["punjab", "पंजाब"],
    "haryana": ["haryana", "हरियाणा"],
    "kerala": ["kerala", "केरल"],
    "odisha": ["odisha", "ओडिशा"],
    "assam": ["assam", "असम"],
    "goa": ["goa", "गोवा"],
}

_OCCUPATION_KEYWORDS = {
    "farmer": ["farmer", "farming", "शेतकरी", "शेती", "किसान", "खेती"],
    "student": ["student", "college", "school", "विद्यार्थी", "छात्र", "शिक्षण", "पढ़ाई"],
    "worker": ["worker", "labour", "labor", "कामगार", "मजदूर"],
    "business": ["shopkeeper", "business", "व्यवसाय", "दुकानदार"],
}


def _extract_context_facts(texts: List[str]) -> Dict[str, Any]:
    """Extract state, occupation, and age mentioned in earlier conversation turns or current message."""
    facts: Dict[str, Any] = {}
    combined = " ".join(t for t in texts if isinstance(t, str) and t.strip()).casefold()
    if not combined:
        return facts

    for state_name, aliases in _INDIAN_STATES.items():
        if any(alias.casefold() in combined for alias in aliases):
            facts["state"] = state_name.title()
            break

    for occ, aliases in _OCCUPATION_KEYWORDS.items():
        if any(alias.casefold() in combined for alias in aliases):
            facts["occupation"] = occ
            if occ == "farmer":
                facts["is_farmer"] = True
            break

    age_match = re.search(r"\b(\d{1,3})\s*(?:years?\s*old|yrs?|वर्ष|वर्षे|साल)\b", combined)
    if age_match:
        age_val = int(age_match.group(1))
        if 0 < age_val <= 110:
            facts["age"] = age_val

    return facts

# Problem-domain keyword signals (English, Marathi, Hindi, mixed/transliterated)
_PROBLEM_SIGNALS: Dict[str, List[str]] = {
    "agriculture": [
        "farmer", "farming", "farm", "agriculture", "crop", "crops", "land", "irrigation", "solar pump",
        "kisan", "sheti", "shetkari", "kheti", "krishi", "fasal", "bima",
        "शेतकरी", "शेती", "शेत", "पीक", "पिक", "कृषी", "विमा", "सौर",
        "किसान", "खेती", "कृषि", "फसल", "जमीन", "खेत", "बीमा", "सिंचाई",
    ],
    "girl_child_education": [
        "daughter", "daughters", "girl child", "girl", "girls",
        "school", "college", "student", "students", "study", "studies", "education", "scholarship", "scholarships", "fees", "tuition",
        "mulgi", "muli", "mulichya", "beti", "balika", "shikshan", "padhai", "ladki", "shishyavrutti",
        "मुलगी", "मुली", "मुलीच्या", "मुलीसाठी", "मुलीचे", "लेक", "शिक्षण", "शाळा", "कॉलेज", "विद्यार्थी", "शिष्यवृत्ती",
        "बेटी", "बालिका", "लड़की", "लडकी", "शिक्षा", "पढ़ाई", "पढाई", "स्कूल", "छात्रवृत्ति", "छात्र",
    ],
    "women": [
        "woman", "women", "wife", "mother", "sister", "widow", "female", "lady", "pregnant", "maternity", "lpg", "gas", "ujjwala",
        "mahila", "baai", "ladki", "bahin", "behna",
        "महिला", "बाई", "स्त्री", "बहीण", "विधवा", "लाडकी", "पत्नी", "आई", "गर्भवती", "मातृत्व", "गॅस", "उज्ज्वला",
        "औरत", "बहन", "बहिन", "लाड़की", "गर्भवती", "मातृ", "गैस",
    ],
    "housing": [
        "house", "home", "housing", "shelter", "construct", "build house", "awas", "awaas",
        "gharkul", "ghar", "makan", "makaan", "pucca",
        "घर", "घरकुल", "घर बांध", "बांधण्यासाठी", "निवास", "आवास", "मकान", "घर बनाने", "घर बनवण्यासाठी",
    ],
    "healthcare": [
        "health", "hospital", "medical", "medicine", "treatment", "doctor", "surgery", "disease", "insurance", "ayushman",
        "arogya", "ilaj", "dawa", "bimari", "swasthya", "upchar",
        "आरोग्य", "दवाखाना", "उपचार", "आजार", "औषध", "स्वास्थ्य", "अस्पताल", "इलाज", "बीमारी", "दवा", "आयुष्मान",
    ],
    "employment": [
        "job", "jobs", "employment", "unemployed", "unemployment", "skill", "training", "business", "loan", "self employed",
        "worker", "workers", "labour", "labor", "artisan", "vendor", "street vendor", "startup", "mudra", "eshram", "e-shram", "mgnrega", "nrega",
        "naukri", "nokri", "rojgar", "berozgar", "kamgar", "vyavsay", "karagir",
        "नोकरी", "रोजगार", "बेरोजगार", "व्यवसाय", "काम", "नौकरी", "कामगार", "मजदूर", "मजुरी", "कारागीर", "कौशल्य", "कौशल", "कर्ज", "लोन", "उद्योग", "मनरेगा", "ई-श्रम",
    ],
    "pension": [
        "pension", "senior citizen", "senior citizens", "elderly", "old age", "retired", "vriddha", "destitute",
        "वृद्ध", "ज्येष्ठ", "पेन्शन", "पेंशन", "बुजुर्ग", "निराधार", "वृद्धापकाळ", "निवृत्तीवेतन",
    ],
    "disability": [
        "disability", "disabled", "handicap", "handicapped", "divyang", "udid", "pwd", "swavlamban",
        "दिव्यांग", "अपंग", "विकलांग", "स्वावलंबन",
    ],
    "food_security": [
        "ration", "ration card", "food", "food grain", "grain", "wheat", "rice", "nfsa", "onorc",
        "रेशन", "शिधापत्रिका", "राशन", "अन्न", "धान्य", "खाद्य",
    ],
    "water_infrastructure": [
        "water", "drinking water", "tap", "tap water", "jal jeevan", "har ghar jal",
        "पाणी", "पिण्याचे पाणी", "नल", "जल जीवन", "पानी", "पीने का पानी",
    ],
    "financial_support": [
        "financial", "money", "income", "poor", "poverty", "economic",
        "financial assistance", "government assistance", "welfare", "family",
        "household", "allowance", "need help", "economic condition",
        "paisa", "paise", "madat", "sahayata", "arthik", "garib", "kutumb", "parivar",
        "आर्थिक", "मदत", "पैसे", "पैसा", "गरीब", "गरीबी", "परिस्थिती", "कुटुंब", "कुटुंबाची",
        "सहाय्य", "अनुदान", "लाभ", "सहायता", "परिवार", "आर्थिक स्थिति", "रुपये", "निधी",
    ],
}

# Pure conversational messages that should NOT trigger scheme lists
_CONVERSATIONAL_ONLY = {
    "hi", "hello", "hey", "namaste", "namaskar", "good morning", "good evening",
    "thanks", "thank you", "bye", "goodbye", "who are you",
    "नमस्कार", "नमस्ते", "हॅलो", "धन्यवाद", "आभारी आहे", "शुक्रिया", "पुन्हा भेटू", "अलविदा",
}

# Specific domains that must actually be present in matched schemes (avoid returning unrelated schemes!)
_SPECIFIC_DOMAINS = {"housing", "healthcare", "employment", "pension", "disability", "food_security", "water_infrastructure"}

_UI_TEXT = {
    "en": {
        "intro": "Based on what you shared, I searched the GramSetu scheme database and found the following potentially relevant government scheme(s). You do not need to know the scheme name.",
        "preliminary_note": "Note: These are potentially relevant schemes based on currently available GramSetu records. Final eligibility and approval are decided by the official government authority.",
        "no_match_generic": "I searched the GramSetu scheme database for your situation, but I could not find a matching verified scheme record for this specific need right now.",
        "no_match_domain": {
            "housing": "I understand you are looking for housing assistance. Right now, no housing scheme record is loaded in the GramSetu database, so I cannot provide unverified housing scheme details. Please check official government portals (such as pmayg.nic.in / maharashtra.gov.in) or ask about agriculture, women welfare, or girl-child schemes currently indexed.",
            "healthcare": "I understand you are looking for healthcare support. Right now, no healthcare scheme record is loaded in the GramSetu database, so I will not invent scheme details. Please check official portals or contact your nearest government health centre.",
            "employment": "I understand you are looking for employment or livelihood support. Right now, no employment scheme record is loaded in the GramSetu database. Please check official government portals or update your need.",
            "pension": "I understand you are looking for pension or senior-citizen support. Right now, no pension scheme record is loaded in the GramSetu database. Please verify on official government portals.",
        },
        "why_label": "Why relevant",
        "benefits_label": "Main benefits",
        "eligibility_label": "Eligibility criteria",
        "docs_label": "Required documents",
        "steps_label": "Application process",
        "source_label": "Official source",
        "status_label": "Verification status",
        "status_verified": "Verified",
        "status_under_verification": "Under Verification",
        "status_unverified": "Unverified",
        "elig_preliminary": "Potentially relevant — full eligibility not yet confirmed",
        "elig_eligible": "Preliminary match (verification required)",
        "elig_ineligible": "May not meet current recorded rule",
        "follow_intro": "To narrow this down further, please share:",
        "q_state": "Which state do you live in?",
        "q_occupation": "What is your occupation?",
        "q_age": "What is your age group (or beneficiary's age)?",
        "q_category": "Is the assistance needed for education, agriculture, housing, healthcare, or another need?",
        "reason_agri": "Matches your agriculture / farmer financial support need.",
        "reason_girl": "Matches your need for girl-child support and education assistance.",
        "reason_women": "Matches women financial support and family welfare criteria.",
        "reason_housing": "Matches your housing and shelter assistance need.",
        "reason_health": "Matches your healthcare and medical support need.",
        "reason_employment": "Matches your employment, worker, skill, or enterprise support need.",
        "reason_pension": "Matches your pension and senior-citizen / social security need.",
        "reason_disability": "Matches your disability support and certification need.",
        "reason_food": "Matches your food security and subsidized ration need.",
        "reason_water": "Matches your rural drinking water connection need.",
        "reason_financial": "Provides direct financial assistance that may help your family.",
        "reason_profile": "Also aligned with details in your saved profile.",
    },
    "mr": {
        "intro": "तुम्ही सांगितलेल्या गरजेनुसार मी GramSetu योजना डेटाबेसमध्ये शोध घेतला आणि खालील संभाव्य उपयुक्त शासकीय योजना सापडल्या आहेत. तुम्हाला योजनेचे नाव माहीत असण्याची गरज नाही.",
        "preliminary_note": "टीप: या सध्या उपलब्ध GramSetu नोंदींनुसार संभाव्य उपयुक्त योजना आहेत. अंतिम पात्रता आणि मंजुरी संबंधित अधिकृत शासकीय अधिकारी ठरवतात.",
        "no_match_generic": "तुमच्या समस्येनुसार मी GramSetu योजना डेटाबेस तपासला, परंतु या विशिष्ट गरजेसाठी सध्या डेटाबेसमध्ये जुळणारी पडताळलेली योजना उपलब्ध नाही.",
        "no_match_domain": {
            "housing": "तुम्हाला घरकुलासाठी किंवा घर बांधण्यासाठी सरकारी मदत हवी आहे हे मला समजले. सध्या GramSetu डेटाबेसमध्ये घरकुल योजनेची नोंद उपलब्ध नाही, त्यामुळे मी चुकीची माहिती देणार नाही. कृपया अधिकृत शासकीय पोर्टलवर तपासा किंवा सध्या उपलब्ध शेतकरी, महिला व मुलींच्या योजनांबद्दल विचारा.",
            "healthcare": "तुम्हाला आरोग्यविषयक मदतीची गरज आहे हे मला समजले. सध्या GramSetu डेटाबेसमध्ये आरोग्य योजनेची नोंद उपलब्ध नाही. कृपया अधिकृत शासकीय पोर्टल किंवा जवळच्या सरकारी आरोग्य केंद्राशी संपर्क साधा.",
            "employment": "तुम्हाला रोजगार किंवा कामासंदर्भात मदत हवी आहे. सध्या GramSetu डेटाबेसमध्ये रोजगार योजनेची नोंद उपलब्ध नाही. कृपया अधिकृत शासकीय पोर्टलवर तपासा.",
            "pension": "तुम्हाला पेन्शन किंवा ज्येष्ठ नागरिक मदतीची गरज आहे. सध्या GramSetu डेटाबेसमध्ये पेन्शन योजनेची नोंद उपलब्ध नाही. कृपया अधिकृत शासकीय पोर्टलवर तपासा.",
        },
        "why_label": "का उपयुक्त आहे",
        "benefits_label": "मुख्य लाभ",
        "eligibility_label": "पात्रता अटी",
        "docs_label": "आवश्यक कागदपत्रे",
        "steps_label": "अर्ज प्रक्रिया",
        "source_label": "अधिकृत स्रोत",
        "status_label": "पडताळणी स्थिती",
        "status_verified": "पडताळलेली (Verified)",
        "status_under_verification": "पडताळणी प्रक्रियेत (Under Verification)",
        "status_unverified": "अपडताळलेली (Unverified)",
        "elig_preliminary": "संभाव्य उपयुक्त — अंतिम पात्रता अद्याप निश्चित नाही",
        "elig_eligible": "प्राथमिक जुळणी (अधिकृत पडताळणी आवश्यक)",
        "elig_ineligible": "सध्या नोंदवलेल्या अटी पूर्ण होत नाहीत असे दिसते",
        "follow_intro": "अधिक अचूक मार्गदर्शन देण्यासाठी कृपया सांगा:",
        "q_state": "तुम्ही कोणत्या राज्यात राहता?",
        "q_occupation": "तुमचा व्यवसाय कोणता आहे?",
        "q_age": "तुमचा (किंवा लाभार्थीचा) वयोगट काय आहे?",
        "q_category": "तुम्हाला शिक्षण, शेती, घरकुल, आरोग्य की इतर कोणत्या गरजेसाठी मदत हवी आहे?",
        "reason_agri": "तुमच्या शेती आणि शेतकरी आर्थिक मदतीच्या गरजेशी जुळते.",
        "reason_girl": "तुमच्या मुलीच्या शिक्षण आणि आर्थिक सहाय्याच्या गरजेशी जुळते.",
        "reason_women": "महिलांचे आर्थिक स्वावलंबन आणि कौटुंबिक मदतीशी जुळते.",
        "reason_housing": "तुमच्या घरकुल आणि निवास सहाय्याच्या गरजेशी जुळते.",
        "reason_health": "तुमच्या आरोग्य आणि वैद्यकीय उपचाराच्या गरजेशी जुळते.",
        "reason_employment": "तुमच्या रोजगार, कामगार, कौशल्य किंवा व्यवसाय सहाय्याच्या गरजेशी जुळते.",
        "reason_pension": "तुमच्या पेन्शन आणि सामाजिक सुरक्षा मदतीच्या गरजेशी जुळते.",
        "reason_disability": "तुमच्या दिव्यांग सहाय्य आणि ओळखपत्राच्या गरजेशी जुळते.",
        "reason_food": "तुमच्या अन्न सुरक्षा आणि रेशन मदतीच्या गरजेशी जुळते.",
        "reason_water": "तुमच्या ग्रामीण पिण्याच्या पाण्याच्या गरजेशी जुळते.",
        "reason_financial": "तुमच्या कुटुंबासाठी थेट आर्थिक मदत देणारी योजना आहे.",
        "reason_profile": "तुमच्या जतन केलेल्या प्रोफाइल माहितीनुसारही सुसंगत आहे.",
    },
    "hi": {
        "intro": "आपकी समस्या के आधार पर मैंने GramSetu योजना डेटाबेस में खोज की और नीचे दी गई संभावित रूप से उपयोगी सरकारी योजनाएँ मिली हैं। आपको योजना का नाम जानने की ज़रूरत नहीं है।",
        "preliminary_note": "नोट: ये वर्तमान में उपलब्ध GramSetu रिकॉर्ड के अनुसार संभावित रूप से उपयोगी योजनाएँ हैं। अंतिम पात्रता और मंज़ूरी संबंधित आधिकारिक सरकारी अधिकारी तय करते हैं।",
        "no_match_generic": "मैंने आपकी ज़रूरत के लिए GramSetu योजना डेटाबेस में खोज की, लेकिन वर्तमान में इस विशिष्ट आवश्यकता से मेल खाने वाली कोई सत्यापित योजना रिकॉर्ड उपलब्ध नहीं है।",
        "no_match_domain": {
            "housing": "मैं समझता हूँ कि आप घर बनाने या आवास सहायता चाहते हैं। फिलहाल GramSetu डेटाबेस में आवास योजना का कोई रिकॉर्ड उपलब्ध नहीं है, इसलिए मैं अनुमानित जानकारी नहीं दूँगा। कृपया आधिकारिक सरकारी पोर्टल पर जाँच करें या उपलब्ध किसान, महिला और बालिका योजनाओं के बारे में पूछें।",
            "healthcare": "मैं समझता हूँ कि आपको स्वास्थ्य सहायता चाहिए। फिलहाल GramSetu डेटाबेस में स्वास्थ्य योजना का कोई रिकॉर्ड उपलब्ध नहीं है। कृपया आधिकारिक सरकारी पोर्टल या नज़दीकी सरकारी स्वास्थ्य केंद्र से संपर्क करें।",
            "employment": "मैं समझता हूँ कि आपको रोज़गार सहायता चाहिए। फिलहाल GramSetu डेटाबेस में रोज़गार योजना का रिकॉर्ड उपलब्ध नहीं है। कृपया आधिकारिक सरकारी पोर्टल पर जाँच करें।",
            "pension": "मैं समझता हूँ कि आपको पेंशन सहायता चाहिए। फिलहाल GramSetu डेटाबेस में पेंशन योजना का रिकॉर्ड उपलब्ध नहीं है। कृपया आधिकारिक सरकारी पोर्टल पर जाँच करें।",
        },
        "why_label": "यह क्यों प्रासंगिक है",
        "benefits_label": "मुख्य लाभ",
        "eligibility_label": "पात्रता शर्तें",
        "docs_label": "आवश्यक दस्तावेज़",
        "steps_label": "आवेदन प्रक्रिया",
        "source_label": "आधिकारिक स्रोत",
        "status_label": "सत्यापन स्थिति",
        "status_verified": "सत्यापित (Verified)",
        "status_under_verification": "सत्यापन अधीन (Under Verification)",
        "status_unverified": "असत्यापित (Unverified)",
        "elig_preliminary": "संभावित रूप से प्रासंगिक — अंतिम पात्रता अभी पुष्टि नहीं हुई है",
        "elig_eligible": "प्रारंभिक मिलान (आधिकारिक सत्यापन आवश्यक)",
        "elig_ineligible": "वर्तमान दर्ज नियम के अनुसार मेल नहीं खाता",
        "follow_intro": "और सटीक सुझाव के लिए कृपया बताएँ:",
        "q_state": "आप किस राज्य में रहते हैं?",
        "q_occupation": "आपका व्यवसाय क्या है?",
        "q_age": "आपकी (या लाभार्थी की) आयु वर्ग क्या है?",
        "q_category": "क्या सहायता शिक्षा, खेती, आवास, स्वास्थ्य या किसी अन्य ज़रूरत के लिए चाहिए?",
        "reason_agri": "आपकी खेती और किसान आर्थिक सहायता की ज़रूरत से मेल खाती है।",
        "reason_girl": "आपकी बेटी/बालिका शिक्षा और आर्थिक सहायता की ज़रूरत से मेल खाती है।",
        "reason_women": "महिला आर्थिक सहायता और परिवार कल्याण से मेल खाती है।",
        "reason_housing": "आपकी आवास और घर बनाने की सहायता ज़रूरत से मेल खाती है।",
        "reason_health": "आपकी स्वास्थ्य और चिकित्सा सहायता ज़रूरत से मेल खाती है।",
        "reason_employment": "आपकी रोज़गार, कामगार, कौशल या व्यवसाय सहायता ज़रूरत से मेल खाती है।",
        "reason_pension": "आपकी पेंशन और सामाजिक सुरक्षा ज़रूरत से मेल खाती है।",
        "reason_disability": "आपकी दिव्यांग सहायता और प्रमाण-पत्र ज़रूरत से मेल खाती है।",
        "reason_food": "आपकी खाद्य सुरक्षा और राशन सहायता ज़रूरत से मेल खाती है।",
        "reason_water": "आपकी ग्रामीण पेयजल कनेक्शन ज़रूरत से मेल खाती है।",
        "reason_financial": "आपके परिवार के लिए प्रत्यक्ष आर्थिक सहायता प्रदान कर सकती है।",
        "reason_profile": "आपकी सहेजी गई प्रोफ़ाइल जानकारी से भी मेल खाती है।",
    },
}


def _get_optional_user(
    credentials: HTTPAuthorizationCredentials = Depends(optional_bearer),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials:
        return None
    try:
        payload = decode_access_token(credentials.credentials)
        uid = UUID(payload["sub"])
        user = db.query(User).filter(User.user_id == uid).first()
        if user and user.account_status == "active":
            return user
    except (jwt.PyJWTError, ValueError, TypeError, KeyError):
        return None
    return None


def _detect_response_language(query: str, ui_language: Optional[str]) -> str:
    """Respect explicit UI language; infer Devanagari when UI language is absent."""
    if ui_language in ("en", "mr", "hi"):
        return ui_language
    if re.search(r"[\u0900-\u097F]", query):
        mr_markers = ("मला", "माझ्या", "माझा", "आहे", "आहेत", "पाहिजे", "हवी", "हवे", "शेतकरी", "मुली", "घरकुल")
        if any(m in query for m in mr_markers):
            return "mr"
        return "hi"
    return "en"


def _extract_problem_signals(query: str) -> Tuple[List[str], List[Dict[str, Any]]]:
    """Identify problem domains and life events across English, Marathi, Hindi, and mixed phrasing."""
    q_low = (query or "").casefold()
    detected_domains: List[str] = []

    for domain, keywords in _PROBLEM_SIGNALS.items():
        if any(kw.casefold() in q_low for kw in keywords):
            detected_domains.append(domain)

    # Also invoke existing ai-engine life event detector
    life_events: List[Dict[str, Any]] = []
    try:
        life_events = detect_life_events(text=query)
    except Exception:
        life_events = []

    for ev in life_events:
        ev_name = ev.get("event")
        if ev_name == "agriculture" and "agriculture" not in detected_domains:
            detected_domains.append("agriculture")
        elif ev_name == "education" and "girl_child_education" not in detected_domains:
            detected_domains.append("girl_child_education")
        elif ev_name == "housing" and "housing" not in detected_domains:
            detected_domains.append("housing")
        elif ev_name == "employment" and "employment" not in detected_domains:
            detected_domains.append("employment")
        elif ev_name == "old_age" and "pension" not in detected_domains:
            detected_domains.append("pension")

    return detected_domains, life_events


def _is_conversational_only(query: str, domains: List[str]) -> bool:
    if domains:
        return False
    norm = re.sub(r"[?!.,।]+", "", (query or "").strip().casefold())
    return norm in _CONVERSATIONAL_ONLY


def _has_term(text: str, term: str) -> bool:
    """Match ASCII terms on word boundaries so 'nsp' does not match 'transparent' or 'house' match 'household'."""
    t = term.casefold()
    if all(ord(ch) < 128 for ch in t):
        return bool(re.search(rf"(?<![a-z0-9]){re.escape(t)}(?![a-z0-9])", text))
    return t in text


def _scheme_domain_tags(bundle: Dict[str, Any]) -> set[str]:
    """Infer actual domains strictly from real database text fields (never invented)."""
    core_blob = " ".join([
        str(bundle.get("scheme_name") or ""),
        str(bundle.get("scheme_code") or ""),
        str(bundle.get("description") or ""),
        str(bundle.get("scheme_category") or ""),
    ]).casefold()
    blob = " ".join([
        core_blob,
        " ".join(r.get("rule_name", "") + " " + (r.get("rule_description") or "") for r in bundle.get("rules", [])),
    ]).casefold()

    tags: set[str] = set()
    if any(_has_term(blob, k) for k in ("farmer", "farmers", "kisan", "agriculture", "agricultural", "landholding", "crop", "crops", "mandi", "apmc", "solar pump", "solar agricultural")):
        tags.add("agriculture")
    if any(_has_term(core_blob, k) for k in ("girl child", "girl children", "daughter", "education", "scholarship", "scholarships", "lek ladki", "sukanya", "student", "students", "mahadbt", "nsp")):
        tags.add("girl_child_education")
    if any(_has_term(core_blob, k) for k in ("women", "woman", "mahila", "ladki bahin", "pregnant", "maternity", "mothers", "widow", "widows", "ujjwala", "lpg")):
        tags.add("women")
    if any(_has_term(core_blob, k) for k in ("housing", "awaas", "awas", "house", "houses", "shelter", "gramin housing", "ramai", "pucca house", "pucca houses")):
        tags.add("housing")
    if any(_has_term(core_blob, k) for k in ("health", "hospital", "hospitalization", "medical", "ayushman", "treatment", "pmjay", "mjpjay", "arogya")):
        tags.add("healthcare")
    if any(_has_term(core_blob, k) for k in ("employment", "mgnrega", "job card", "wage", "livelihood", "worker", "workers", "unorganised", "artisan", "artisans", "craftspeople", "street vendor", "street vendors", "micro-enterprise", "micro-enterprises", "mudra", "skill", "skilling", "apprenticeship", "pmegp", "vishwakarma", "svanidhi")):
        tags.add("employment")
    if any(_has_term(core_blob, k) for k in ("pension", "pensions", "old age", "senior citizen", "senior citizens", "destitute", "shravanbal", "niradhar", "nsap", "maandhan", "apy")):
        tags.add("pension")
    if any(_has_term(core_blob, k) for k in ("disability", "disabled", "udid", "swavlamban", "pwd", "pwds", "divyang", "दिव्यांग")):
        tags.add("disability")
    if any(_has_term(core_blob, k) for k in ("food security", "food grain", "food grains", "nfsa", "onorc", "fair price", "subsidized food", "ration")):
        tags.add("food_security")
    if any(_has_term(core_blob, k) for k in ("drinking water", "tap connection", "tap connections", "jal jeevan", "har ghar jal")):
        tags.add("water_infrastructure")
    if any(_has_term(core_blob, k) for k in ("financial assistance", "income support", "direct benefit transfer", "dbt")) or bundle.get("benefit_amount"):
        tags.add("financial_support")
    return tags


def _verification_label(scheme_status: str, lang_txt: Dict[str, Any]) -> str:
    if scheme_status == "active":
        return lang_txt["status_verified"]
    if scheme_status == "under_verification":
        return lang_txt["status_under_verification"]
    return lang_txt["status_unverified"]


def _build_follow_up_questions(
    domains: List[str],
    user_profile: Dict[str, Any],
    lang_txt: Dict[str, Any],
    has_matches: bool,
) -> List[str]:
    questions: List[str] = []
    if not user_profile.get("state"):
        questions.append(lang_txt["q_state"])
    if not domains and not has_matches:
        questions.append(lang_txt["q_category"])
    elif "financial_support" in domains and len(domains) == 1:
        if not user_profile.get("occupation"):
            questions.append(lang_txt["q_occupation"])
        if not user_profile.get("age"):
            questions.append(lang_txt["q_age"])
    elif "girl_child_education" in domains or "women" in domains:
        if not user_profile.get("age"):
            questions.append(lang_txt["q_age"])
    elif "agriculture" in domains:
        # User already indicated farming/agriculture; don't re-ask occupation
        pass

    return questions[:3]


def _discover_schemes_from_db(
    db: Session,
    query: str,
    domains: List[str],
    user_profile: Dict[str, Any],
    language: str,
) -> Dict[str, Any]:
    """Search real PostgreSQL schemes and rank them against the citizen's problem."""
    lang_txt = _UI_TEXT.get(language, _UI_TEXT["en"])
    bundles = load_scheme_bundle(db, include_unverified=True)

    # Check if the query asks exclusively for a specific domain with no DB scheme
    query_specific = [d for d in domains if d in _SPECIFIC_DOMAINS]
    domain_set = set(domains)
    query_tokens = {
        tok for tok in re.findall(r"[a-zA-Z0-9\u0900-\u097F]+", (query or "").casefold())
        if len(tok) >= 3 and tok not in _SEARCH_STOPWORDS
    }

    ranked: List[Tuple[int, Dict[str, Any], List[str]]] = []

    for b in bundles:
        tags = _scheme_domain_tags(b)
        score = 0
        reasons: List[str] = []

        # Direct keyword hit in DB name/code/description + multilingual search tags
        searchable = " ".join([
            str(b.get("scheme_name") or ""),
            str(b.get("scheme_code") or ""),
            str(b.get("description") or ""),
            _MULTILINGUAL_SEARCH_TAGS.get(b.get("scheme_code") or "", ""),
        ]).casefold()
        direct_hits = sum(1 for tok in query_tokens if _has_term(searchable, tok))
        if direct_hits:
            score += direct_hits * 15

        # Problem-domain alignment
        if "agriculture" in domain_set and "agriculture" in tags:
            score += 45
            reasons.append(lang_txt["reason_agri"])
        if "girl_child_education" in domain_set and "girl_child_education" in tags:
            score += 50
            reasons.append(lang_txt["reason_girl"])
        if "women" in domain_set and ("women" in tags or "girl_child_education" in tags):
            score += 35 if "women" in tags else 20
            reasons.append(lang_txt["reason_women"])
        if "housing" in domain_set and "housing" in tags:
            score += 50
            reasons.append(lang_txt["reason_housing"])
        if "healthcare" in domain_set and "healthcare" in tags:
            score += 50
            reasons.append(lang_txt["reason_health"])
        if "employment" in domain_set and "employment" in tags:
            score += 50
            reasons.append(lang_txt["reason_employment"])
        if "pension" in domain_set and "pension" in tags:
            score += 50
            reasons.append(lang_txt["reason_pension"])
        if "disability" in domain_set and "disability" in tags:
            score += 55
            reasons.append(lang_txt["reason_disability"])
        if "food_security" in domain_set and "food_security" in tags:
            score += 55
            reasons.append(lang_txt["reason_food"])
        if "water_infrastructure" in domain_set and "water_infrastructure" in tags:
            score += 55
            reasons.append(lang_txt["reason_water"])

        # Broad financial / family difficulty: match financial_support schemes ONLY when
        # no specific target domain (agriculture, girl_child_education, women, housing, etc.) was named
        primary_specific_domains = domain_set - {"financial_support"}
        if (
            "financial_support" in domain_set
            and "financial_support" in tags
            and not primary_specific_domains
        ):
            score += 28
            if not reasons:
                reasons.append(lang_txt["reason_financial"])

        # Exclude unrelated schemes if the user explicitly requested a specific missing domain
        if query_specific and all(d not in tags for d in query_specific) and direct_hits == 0:
            score = 0

        # Profile context boost (only when scheme already matched the problem)
        if score > 0 and user_profile:
            if user_profile.get("is_farmer") and "agriculture" in tags:
                score += 10
                reasons.append(lang_txt["reason_profile"])
            if user_profile.get("state") and b.get("state"):
                if str(user_profile["state"]).casefold() == str(b["state"]).casefold():
                    score += 8
            elif user_profile.get("state") and not b.get("state"):
                score += 4

        if score >= 25:
            ranked.append((score, b, list(dict.fromkeys(reasons))))

    ranked.sort(key=lambda item: item[0], reverse=True)
    top_matches = ranked[:5]

    recommended_schemes: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []

    for idx, (score, b, reasons) in enumerate(top_matches, start=1):
        elig = evaluate_eligibility(user_profile or {}, b)
        raw_status = elig.get("status", "needs_information")
        if not b.get("is_verified") or not b.get("eligibility"):
            elig_label = lang_txt["elig_preliminary"]
        elif raw_status == "eligible":
            elig_label = lang_txt["elig_eligible"]
        elif raw_status == "ineligible":
            elig_label = lang_txt["elig_ineligible"]
        else:
            elig_label = lang_txt["elig_preliminary"]

        benefit_amount = b.get("benefit_amount")
        benefit_summary = (
            f"₹{benefit_amount:,.0f} ({b['description']})"
            if isinstance(benefit_amount, (int, float))
            else b.get("description")
        )

        rules_list = [
            f"{r.get('rule_name')}: {r.get('rule_description') or ''}".strip(": ")
            for r in b.get("rules", [])
        ]
        docs_list = [d.get("name") for d in b.get("documents", []) if d.get("name")]
        steps_list = [s.get("title") for s in b.get("application_steps", []) if s.get("title")]
        source_url = b.get("official_info_url") or b.get("official_source") or b.get("application_url")
        portal_url = b.get("application_portal_url") or b.get("application_url")
        direct_form_url = b.get("direct_form_url")
        ver_label = _verification_label(b.get("scheme_status", ""), lang_txt)

        recommended_schemes.append({
            "scheme_id": b["scheme_id"],
            "scheme_code": b.get("scheme_code"),
            "scheme_name": b["scheme_name"],
            "scheme_category": b.get("scheme_category"),
            "government_level": b.get("government_level"),
            "state": b.get("state") or "All India",
            "relevance_score": score,
            "relevance_reason": " ".join(reasons) or lang_txt["reason_financial"],
            "benefit_summary": benefit_summary,
            "benefit_amount": benefit_amount,
            "eligibility_status": elig_label,
            "eligibility_criteria": rules_list,
            "required_documents": docs_list,
            "application_steps": steps_list,
            "official_source": source_url,
            "official_info_url": source_url,
            "application_url": portal_url,
            "application_portal_url": portal_url,
            "direct_form_url": direct_form_url,
            "verification_status": ver_label,
            "scheme_status": b.get("scheme_status"),
            "is_verified": bool(b.get("is_verified")),
            "missing_fields": elig.get("missing_fields", []),
        })

        if source_url:
            citations.append({
                "citation_id": idx,
                "doc_id": f"scheme:{b['scheme_id']}",
                "title": b["scheme_name"],
                "source_type": "scheme",
                "source_url": source_url,
                "verification_status": b.get("scheme_status"),
                "score": round(min(1.0, score / 100.0), 4),
            })

    follow_ups = _build_follow_up_questions(
        domains=domains,
        user_profile=user_profile,
        lang_txt=lang_txt,
        has_matches=bool(recommended_schemes),
    )

    # Compose honest, structured text response in the user's language
    if recommended_schemes:
        lines = [lang_txt["intro"], ""]
        for i, s in enumerate(recommended_schemes, start=1):
            lines.append(f"{i}. {s['scheme_name']} [{s['verification_status']}]")
            lines.append(f"   • {lang_txt['why_label']}: {s['relevance_reason']}")
            lines.append(f"   • {lang_txt['benefits_label']}: {s['benefit_summary']}")
            if s["eligibility_criteria"]:
                lines.append(f"   • {lang_txt['eligibility_label']}: {'; '.join(s['eligibility_criteria'])}")
            if s["required_documents"]:
                lines.append(f"   • {lang_txt['docs_label']}: {', '.join(s['required_documents'])}")
            if s["application_steps"]:
                lines.append(f"   • {lang_txt['steps_label']}: {' → '.join(s['application_steps'][:4])}")
            if s["official_source"]:
                lines.append(f"   • {lang_txt['source_label']}: {s['official_source']}")
            lines.append("")
        lines.append(lang_txt["preliminary_note"])
        if follow_ups:
            lines.append("")
            lines.append(lang_txt["follow_intro"])
            for q in follow_ups:
                lines.append(f"• {q}")
        answer_text = "\n".join(lines).strip()
        grounded = True
    else:
        matched_missing = next((d for d in query_specific if d in lang_txt["no_match_domain"]), None)
        answer_text = (
            lang_txt["no_match_domain"][matched_missing]
            if matched_missing
            else lang_txt["no_match_generic"]
        )
        if follow_ups:
            answer_text += "\n\n" + lang_txt["follow_intro"] + "\n" + "\n".join(f"• {q}" for q in follow_ups)
        grounded = False

    return {
        "recommended_schemes": recommended_schemes,
        "citations": citations,
        "follow_up_questions": follow_ups,
        "answer_text": answer_text,
        "grounded": grounded,
        "detected_domains": domains,
    }


def _ensure_schemes_indexed(db: Session) -> int:
    """Index PostgreSQL schemes idempotently into the public RAG namespace."""
    try:
        bundles = load_scheme_bundle(db, include_unverified=True)
        indexed = 0
        for b in bundles:
            docs_text = ", ".join(d["name"] for d in b.get("documents", []) if d.get("name"))
            steps_text = "; ".join(s["title"] for s in b.get("application_steps", []) if s.get("title"))
            rules_text = "; ".join(
                f"{r.get('rule_name')}: {r.get('rule_description') or ''}"
                for r in b.get("rules", [])
            )
            tags = _MULTILINGUAL_SEARCH_TAGS.get(b.get("scheme_code") or "", "")
            summary = (
                f"Scheme: {b['scheme_name']} ({b.get('scheme_code') or ''})\n"
                f"Status: {b['scheme_status']} (verified={b['is_verified']})\n"
                f"Level: {b['government_level']} | State: {b.get('state') or 'All India'}\n"
                f"Description: {b['description']}\n"
                f"Benefit amount: {b.get('benefit_amount')}\n"
                f"Official portal: {b.get('application_url') or 'N/A'}\n"
                f"Eligibility rules: {rules_text or 'Check official portal'}\n"
                f"Documents listed: {docs_text or 'Check official portal'}\n"
                f"Steps: {steps_text or 'Check official portal'}\n"
                f"Keywords: {tags}"
            )
            res = index_raw_text(
                doc_id=f"scheme:{b['scheme_id']}",
                text=summary,
                source_title=b["scheme_name"],
                namespace="public",
                source_url=b.get("official_source"),
                source_type="scheme",
                extra_metadata={"verification_status": b["scheme_status"]},
            )
            if res.get("success"):
                indexed += 1
        return indexed
    except Exception as exc:
        monitor.record_exception("rag_scheme_index", exc)
        return 0


@router.get("/rag/status")
def get_rag_status():
    return vector_store.status()


@router.post("/rag/index-schemes")
def trigger_scheme_indexing(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = _ensure_schemes_indexed(db)
    return {
        "success": True,
        "schemes_indexed": count,
        "store": vector_store.status(),
    }


@router.post("/chat")
def chat_with_assistant(
    payload: ChatRequest,
    optional_user: Optional[User] = Depends(_get_optional_user),
    db: Session = Depends(get_db),
):
    message = payload.message.strip()
    target_lang = _detect_response_language(message, payload.language)
    user_key = str(optional_user.user_id) if optional_user else "guest_session"
    user_profile: Dict[str, Any] = {}
    user_ctx_summary = None

    if optional_user:
        profile_obj = (
            db.query(CitizenProfile)
            .filter(CitizenProfile.user_id == optional_user.user_id)
            .first()
        )
        if profile_obj:
            user_profile = citizen_profile_to_dict(profile_obj)
            user_ctx_summary = ", ".join(
                f"{k}={v}" for k, v in user_profile.items() if v not in (None, "", False)
            )

    # Gather conversation history text to retain context across turns
    prior_user_texts: List[str] = []
    if optional_user and payload.conversation_id:
        try:
            prev_msgs = (
                db.query(AIMessage)
                .join(AIConversation, AIMessage.conversation_id == AIConversation.conversation_id)
                .filter(
                    AIConversation.conversation_id == payload.conversation_id,
                    AIConversation.user_id == optional_user.user_id,
                    AIMessage.sender_role == "user",
                )
                .order_by(AIMessage.created_at.asc())
                .all()
            )
            prior_user_texts = [m.message_content for m in prev_msgs if m.message_content]
        except Exception:
            prior_user_texts = []
    else:
        try:
            from assistant.user_query_handler import get_conversation as get_mem_conversation

            mem_hist = get_mem_conversation(user_key).get("history", [])
            prior_user_texts = [
                m.get("message", "")
                for m in mem_hist
                if isinstance(m, dict) and m.get("role") == "user"
            ]
        except Exception:
            prior_user_texts = []

    # Merge explicit profile fields with facts already shared in the conversation
    convo_facts = _extract_context_facts(prior_user_texts + [message])
    for fk, fv in convo_facts.items():
        if not user_profile.get(fk):
            user_profile[fk] = fv

    if user_profile:
        user_ctx_summary = ", ".join(
            f"{k}={v}" for k, v in user_profile.items() if v not in (None, "", False)
        )

    domains, _life_events = _extract_problem_signals(message)
    is_chat_only = _is_conversational_only(message, domains)

    recommended_schemes: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []
    follow_ups: List[str] = []
    provider = "rule_based"
    grounded = False
    rag_result = None

    # Step 1: Problem-based DB scheme discovery for non-greeting queries
    if not is_chat_only:
        try:
            discovery = _discover_schemes_from_db(
                db=db,
                query=message,
                domains=domains,
                user_profile=user_profile,
                language=target_lang,
            )
            recommended_schemes = discovery["recommended_schemes"]
            citations = discovery["citations"]
            follow_ups = discovery["follow_up_questions"]
            grounded = discovery["grounded"]

            if recommended_schemes or domains:
                provider = "db_scheme_discovery"
                rag_result = {
                    "success": True,
                    "grounded": True,
                    "provider": provider,
                    "answer": discovery["answer_text"],
                    "citations": citations,
                }
        except Exception as exc:
            monitor.record_exception("scheme_discovery_assistant", exc)

    # Step 2: If no problem domain matched, also check RAG (e.g., user-uploaded docs or specific scheme text)
    if rag_result is None and payload.use_rag and not is_chat_only:
        try:
            if vector_store.status().get("total_chunks", 0) == 0:
                _ensure_schemes_indexed(db)
            rag_res = run_rag_query(
                query=message,
                user_id=str(optional_user.user_id) if optional_user else None,
                language=target_lang,
                top_k=4,
                min_score=0.22,
                user_context_summary=user_ctx_summary,
            )
            if rag_res.get("success") and rag_res.get("grounded"):
                rag_result = rag_res
                citations = rag_res.get("citations", [])
                provider = rag_res.get("provider", "extractive_rag")
                grounded = True
        except Exception as exc:
            monitor.record_exception("rag_query", exc)

    result = process_user_request(
        user_id=user_key,
        query=message,
        preferred_language=target_lang,
        rag_result=rag_result,
    )

    if not result.get("success"):
        monitor.record_event(
            "ai_assistant",
            "assistant_failure",
            status="error",
            details={"error": result.get("error")},
        )
        raise HTTPException(
            status_code=503,
            detail=result.get("error", "AI Assistant service is currently unavailable."),
        )

    final_followups = follow_ups if (follow_ups or recommended_schemes or domains) else result.get("follow_up_questions", [])
    final_intent = "government_scheme" if (recommended_schemes or domains) else result.get("intent")

    conversation_id = None
    if optional_user:
        try:
            now = datetime.now(timezone.utc)
            conv = None
            if payload.conversation_id:
                conv = (
                    db.query(AIConversation)
                    .filter(
                        AIConversation.conversation_id == payload.conversation_id,
                        AIConversation.user_id == optional_user.user_id,
                    )
                    .first()
                )
            if not conv:
                conv = AIConversation(
                    user_id=optional_user.user_id,
                    conversation_title=message[:80],
                    language_code=target_lang,
                    conversation_channel="text",
                    conversation_status="active",
                    last_message_at=now,
                )
                db.add(conv)
                db.flush()
            else:
                conv.last_message_at = now

            db.add(AIMessage(
                conversation_id=conv.conversation_id,
                sender_role="user",
                message_type="text",
                message_content=message,
                language_code=target_lang,
            ))
            db.add(AIMessage(
                conversation_id=conv.conversation_id,
                sender_role="assistant",
                message_type="text",
                message_content=result.get("ai_response") or "",
                language_code=target_lang,
                ai_provider=provider,
                metadata_={
                    "citations": citations,
                    "grounded": grounded,
                    "recommended_schemes": recommended_schemes,
                    "detected_domains": domains,
                },
            ))
            db.commit()
            conversation_id = str(conv.conversation_id)
        except Exception as exc:
            db.rollback()
            monitor.record_exception("assistant_db_persist", exc)

    return {
        "success": True,
        "conversation_id": conversation_id,
        "language": target_lang,
        "language_name": {"en": "English", "mr": "Marathi", "hi": "Hindi"}.get(target_lang, "English"),
        "intent": final_intent,
        "topic": domains[0] if domains else result.get("topic"),
        "detected_domains": domains,
        "selected_tool": "scheme_discovery_rag" if recommended_schemes else result.get("selected_tool"),
        "ai_response": result.get("ai_response"),
        "provider": provider,
        "grounded": grounded,
        "recommended_schemes": recommended_schemes,
        "citations": citations,
        "follow_up_questions": final_followups,
        "persisted": bool(conversation_id),
        "timestamp": result.get("timestamp"),
    }


@router.get("/conversations")
def list_conversations(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    rows = (
        db.query(AIConversation)
        .filter(AIConversation.user_id == uid)
        .order_by(AIConversation.last_message_at.desc().nullslast(), AIConversation.started_at.desc())
        .limit(30)
        .all()
    )
    return {
        "total": len(rows),
        "conversations": [
            {
                "conversation_id": str(c.conversation_id),
                "title": c.conversation_title,
                "language_code": c.language_code,
                "status": c.conversation_status,
                "started_at": c.started_at.isoformat() if c.started_at else None,
                "last_message_at": c.last_message_at.isoformat() if c.last_message_at else None,
            }
            for c in rows
        ],
    }


@router.get("/conversations/{conversation_id}")
def get_conversation_messages(
    conversation_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.conversation_id == conversation_id, AIConversation.user_id == uid)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    messages = (
        db.query(AIMessage)
        .filter(AIMessage.conversation_id == conv.conversation_id)
        .order_by(AIMessage.created_at.asc())
        .all()
    )
    return {
        "conversation_id": str(conv.conversation_id),
        "title": conv.conversation_title,
        "language_code": conv.language_code,
        "messages": [
            {
                "message_id": str(m.message_id),
                "sender_role": m.sender_role,
                "content": m.message_content,
                "language_code": m.language_code,
                "provider": m.ai_provider,
                "metadata": m.metadata_ or {},
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ],
    }


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: UUID,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    uid = UUID(str(current_user.user_id))
    conv = (
        db.query(AIConversation)
        .filter(AIConversation.conversation_id == conversation_id, AIConversation.user_id == uid)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    db.query(AIMessage).filter(AIMessage.conversation_id == conv.conversation_id).delete()
    db.delete(conv)
    db.commit()
    return {"deleted": True, "conversation_id": str(conversation_id)}


class ScamCheckRequest(BaseModel):
    text: str = Field(min_length=3, max_length=3000)
    url: Optional[str] = Field(default=None, max_length=500)
    language: str = Field(default="en", pattern="^(en|mr|hi)$")


_SCAM_SIGNALS = [
    ("otp_pin", 35, ("otp", "cvv", "atm pin", "upi pin", "share code", "password", "ओटीपी", "पिन", "पासवर्ड")),
    ("fee_demand", 30, ("registration fee", "processing fee", "pay now", "pay ₹", "send money", "deposit fee", "upfront", "charges apply", "शुल्क", "फीस", "पैसे भरा", "पैसे पाठवा", "पैसे भेजें", "डिपॉजिट")),
    ("lottery_fake", 30, ("congratulations", "lucky winner", "selected for free", "free laptop", "free mobile", "claim prize", "lottery", "jackpot", "बक्षीस", "लॉटरी", "विजेता", "मुफ्त मोबाइल", "इनाम")),
    ("urgency", 18, ("urgent", "expires today", "last chance", "within 1 hour", "blocked today", "forward to 5", "forward to 10", "तत्काळ", "आज शेवटचा", "तुरंत", "आज अंतिम", "फॉरवर्ड")),
    ("apk_install", 40, (".apk", "download app", "install file", "remote access", "anydesk", "teamviewer")),
]

_SHORTENERS = ("bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "rb.gy", "is.gd", "shorturl.at")

_SCAM_LABELS = {
    "en": {
        "otp_pin": "Asks for OTP, PIN, CVV, or password — official government schemes NEVER ask for these via SMS/WhatsApp/calls.",
        "fee_demand": "Demands an upfront registration or processing fee.",
        "lottery_fake": "Uses lottery, prize, or 'lucky winner' language typical of fake scheme messages.",
        "urgency": "Creates urgent deadline pressure or asks you to forward the message.",
        "apk_install": "Asks to install an APK or remote-access app (high malware/fraud risk).",
        "short_url": "Uses a shortened link that hides the real destination domain.",
        "unknown_url": "Contains a link not matching any official portal currently stored in GramSetu.",
        "non_gov_url": "Link domain does not end in .gov.in or .nic.in — verify carefully before clicking.",
        "level_high": "High Risk — Strong Scam Indicators",
        "level_medium": "Medium Risk — Verify Before Acting",
        "level_low": "Low Recorded Risk — Still Verify Officially",
        "safe_actions": [
            "Do NOT share OTP, UPI PIN, bank password, or Aadhaar OTP with anyone.",
            "Do NOT send money to personal UPI IDs or mobile numbers for government schemes.",
            "Open official portals directly by typing the verified address yourself.",
        ],
        "disclaimer": "Automated risk check only — GramSetu cannot guarantee that an unknown link is safe or officially verify third-party messages.",
    },
    "mr": {
        "otp_pin": "ओटीपी, पिन, CVV किंवा पासवर्ड मागितला आहे — शासकीय योजना हे कधीही मेसेज किंवा कॉलवर मागत नाहीत.",
        "fee_demand": "नोंदणी किंवा प्रक्रियेसाठी आगाऊ पैसे मागितले आहेत.",
        "lottery_fake": "लॉटरी किंवा बक्षीस जिंकल्यासारखी संशयास्पद भाषा वापरली आहे.",
        "urgency": "घाई करण्याची किंवा मेसेज इतरांना फॉरवर्ड करण्याची दबावयुक्त भाषा आहे.",
        "apk_install": "APK फाइल किंवा रिमोट-अ‍ॅक्सेस अ‍ॅप डाउनलोड करण्यास सांगितले आहे (अत्यंत धोकादायक).",
        "short_url": "लपवलेल्या शॉर्ट लिंकचा वापर केला आहे.",
        "unknown_url": "ही लिंक GramSetu मध्ये नोंदवलेल्या अधिकृत शासकीय पोर्टलशी जुळत नाही.",
        "non_gov_url": "लिंकचे डोमेन .gov.in किंवा .nic.in नाही — क्लिक करण्यापूर्वी काळजीपूर्वक तपासा.",
        "level_high": "उच्च धोका — फसवणुकीची स्पष्ट चिन्हे",
        "level_medium": "मध्यम धोका — खात्री केल्याशिवाय कृती करू नका",
        "level_low": "कमी चिन्हे — तरीही अधिकृत पोर्टलवर खात्री करा",
        "safe_actions": [
            "कोणालाही OTP, UPI PIN, पासवर्ड किंवा आधार OTP देऊ नका.",
            "शासकीय योजनेसाठी वैयक्तिक मोबाइल क्रमांक किंवा UPI वर पैसे पाठवू नका.",
            "अधिकृत पोर्टल स्वतः ब्राउझरमध्ये टाइप करून उघडा.",
        ],
        "disclaimer": "ही फक्त स्वयंचलित प्राथमिक तपासणी आहे — कोणतीही अनोळखी लिंक १००% सुरक्षित असल्याची हमी नाही.",
    },
    "hi": {
        "otp_pin": "OTP, पिन, CVV या पासवर्ड माँगा गया है — सरकारी योजनाएँ कभी भी मैसेज या कॉल पर यह नहीं माँगतीं।",
        "fee_demand": "पंजीकरण या प्रोसेसिंग के नाम पर अग्रिम पैसे माँगे गए हैं।",
        "lottery_fake": "लॉटरी, इनाम या विजेता जैसी संदिग्ध भाषा का उपयोग हुआ है।",
        "urgency": "तुरंत कार्रवाई करने या मैसेज फॉरवर्ड करने का दबाव बनाया गया है।",
        "apk_install": "APK फ़ाइल या रिमोट-एक्सेस ऐप डाउनलोड करने को कहा गया है (गंभीर जोखिम)।",
        "short_url": "असली वेबसाइट छुपाने वाले शॉर्ट लिंक का उपयोग किया गया है।",
        "unknown_url": "यह लिंक GramSetu में दर्ज किसी आधिकारिक पोर्टल से मेल नहीं खाता।",
        "non_gov_url": "लिंक का डोमेन .gov.in या .nic.in नहीं है — क्लिक करने से पहले जाँचें।",
        "level_high": "उच्च जोखिम — धोखाधड़ी के गंभीर संकेत",
        "level_medium": "मध्यम जोखिम — कार्रवाई से पहले सत्यापित करें",
        "level_low": "कम संकेत — फिर भी आधिकारिक पोर्टल पर पुष्टि करें",
        "safe_actions": [
            "किसी को भी OTP, UPI PIN, पासवर्ड या आधार OTP न बताएँ।",
            "सरकारी योजना के लिए निजी UPI या मोबाइल नंबर पर पैसे न भेजें।",
            "आधिकारिक पोर्टल का पता स्वयं ब्राउज़र में टाइप करके खोलें।",
        ],
        "disclaimer": "यह केवल स्वचालित जोखिम जाँच है — किसी भी अनजान लिंक के पूरी तरह सुरक्षित होने की गारंटी नहीं है।",
    },
}


def _extract_host(raw_url: str) -> str:
    from urllib.parse import urlparse
    candidate = raw_url.strip()
    if not candidate.startswith(("http://", "https://")):
        candidate = "https://" + candidate
    try:
        host = (urlparse(candidate).hostname or "").casefold()
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


@router.post("/scam-check")
def check_scheme_scam(
    payload: ScamCheckRequest,
    db: Session = Depends(get_db),
):
    """Government Scheme Scam Detector backed by real official domains in PostgreSQL."""
    txt = _SCAM_LABELS.get(payload.language, _SCAM_LABELS["en"])
    combined = f"{payload.text} {payload.url or ''}"
    combined_low = combined.casefold()

    # Load all real official hosts dynamically from PostgreSQL
    bundles = load_scheme_bundle(db, include_unverified=True)
    host_to_schemes: Dict[str, List[Dict[str, str]]] = {}
    for b in bundles:
        for u in (b.get("official_info_url"), b.get("application_portal_url"), b.get("direct_form_url")):
            if u:
                h = _extract_host(u)
                if h:
                    host_to_schemes.setdefault(h, [])
                    if not any(s["scheme_code"] == b.get("scheme_code") for s in host_to_schemes[h]):
                        host_to_schemes[h].append({
                            "scheme_code": b.get("scheme_code") or "",
                            "scheme_name": b["scheme_name"],
                            "official_url": u,
                        })

    risk_score = 0
    red_flags: List[str] = []
    for key, weight, kws in _SCAM_SIGNALS:
        if any(kw.casefold() in combined_low for kw in kws):
            risk_score += weight
            red_flags.append(txt[key])

    # Extract URLs from text + explicit url field
    found_urls = re.findall(r"(?:https?://|www\.)[^\s,;<>\"']+", combined, flags=re.IGNORECASE)
    if payload.url and payload.url.strip() not in found_urls:
        found_urls.append(payload.url.strip())

    matched_official: List[Dict[str, str]] = []
    suspicious_urls: List[str] = []
    for u in list(dict.fromkeys(found_urls))[:10]:
        host = _extract_host(u)
        if not host:
            continue
        if any(host == sh or host.endswith("." + sh) for sh in _SHORTENERS):
            risk_score += 25
            suspicious_urls.append(u)
            if txt["short_url"] not in red_flags:
                red_flags.append(txt["short_url"])
        elif any(host == oh or host.endswith("." + oh) for oh in host_to_schemes):
            for oh, entries in host_to_schemes.items():
                if host == oh or host.endswith("." + oh):
                    for e in entries:
                        if not any(m["scheme_code"] == e["scheme_code"] for m in matched_official):
                            matched_official.append(e)
        else:
            suspicious_urls.append(u)
            if host.endswith(".gov.in") or host.endswith(".nic.in"):
                risk_score += 5
                if txt["unknown_url"] not in red_flags:
                    red_flags.append(txt["unknown_url"])
            else:
                risk_score += 25
                if txt["non_gov_url"] not in red_flags:
                    red_flags.append(txt["non_gov_url"])

    risk_score = min(100, risk_score)
    if risk_score >= 45:
        level = "high"
        level_label = txt["level_high"]
    elif risk_score >= 20:
        level = "medium"
        level_label = txt["level_medium"]
    else:
        level = "low"
        level_label = txt["level_low"]

    return {
        "risk_level": level,
        "risk_label": level_label,
        "risk_score": risk_score,
        "red_flags": red_flags,
        "matched_official_schemes": matched_official[:5],
        "suspicious_urls": suspicious_urls,
        "safe_actions": txt["safe_actions"],
        "disclaimer": txt["disclaimer"],
    }
