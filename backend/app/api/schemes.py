from pathlib import Path
import sys
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[3]
AI_ENGINE_ROOT = PROJECT_ROOT / "ai-engine"
if str(AI_ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ENGINE_ROOT))

from database.models.scheme import Scheme
from app.core.database import get_db
from app.schemas.scheme import SchemeResponse, SchemeListResponse
from app.services.scheme_adapter import (
    VISIBLE_SCHEME_STATUSES,
    format_scheme_summary,
    load_scheme_bundle,
)
from scheme_intelligence.benefit_convergence import analyze_benefit_convergence
from scheme_intelligence.scheme_relationships import build_relationship_graph


router = APIRouter()


def format_scheme(scheme: Scheme) -> dict:
    return format_scheme_summary(scheme)


@router.get("/", response_model=SchemeListResponse)
def get_schemes(
    search: Optional[str] = None,
    state: Optional[str] = None,
    category: Optional[str] = None,
    include_unverified: bool = Query(
        default=True,
        description="Include schemes marked 'under_verification' with their explicit status.",
    ),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    allowed = VISIBLE_SCHEME_STATUSES if include_unverified else ("active",)
    query = db.query(Scheme).filter(Scheme.scheme_status.in_(allowed))

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            Scheme.scheme_name.ilike(term) | Scheme.description.ilike(term)
        )

    if state:
        query = query.filter(Scheme.state.ilike(state.strip()))

    if category:
        query = query.filter(Scheme.scheme_category.ilike(category.strip()))

    total = query.count()

    schemes = (
        query
        .order_by(Scheme.scheme_name.asc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "schemes": [format_scheme(s) for s in schemes],
    }


@router.get("/network")
def get_benefit_network(
    include_unverified: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    bundles = load_scheme_bundle(db, include_unverified=include_unverified)
    relationship_graph = build_relationship_graph(bundles)
    convergence = analyze_benefit_convergence(bundles)

    nodes = [
        {
            "scheme_id": b["scheme_id"],
            "scheme_code": b["scheme_code"],
            "scheme_name": b["scheme_name"],
            "government_level": b["government_level"],
            "state": b["state"],
            "scheme_category": b["scheme_category"],
            "benefit_amount": b["benefit_amount"],
            "scheme_status": b["scheme_status"],
            "is_verified": b["is_verified"],
        }
        for b in bundles
    ]

    edges = []
    for b in bundles:
        for rel in b["relationships"]:
            edges.append({
                "source_scheme_id": b["scheme_id"],
                "target_scheme_id": rel["target_scheme_id"],
                "relationship_type": rel["type"],
                "explanation": rel["explanation"],
                "verification_status": rel["verification_status"],
            })

    return {
        "total_schemes": len(nodes),
        "nodes": nodes,
        "edges": edges,
        "relationship_graph": relationship_graph,
        "convergence": convergence,
        "verification_notice": (
            "Relationships marked 'pending' or 'unknown' require official "
            "government verification before combining benefits."
        ),
    }


class FamilyMemberInput(BaseModel):
    label: str = Field(min_length=1, max_length=60)
    relation: str = Field(default="member", max_length=40)
    age: Optional[int] = Field(default=None, ge=0, le=120)
    gender: Optional[str] = Field(default=None, max_length=20)
    occupation: Optional[str] = Field(default=None, max_length=40)
    state: Optional[str] = Field(default=None, max_length=60)
    annual_income: Optional[float] = Field(default=None, ge=0)
    is_farmer: Optional[bool] = None
    is_student: Optional[bool] = None


class FamilyBenefitRequest(BaseModel):
    members: list[FamilyMemberInput] = Field(min_length=1, max_length=10)
    language: str = Field(default="en", pattern="^(en|mr|hi)$")


class EmergencyDiscoveryRequest(BaseModel):
    emergency_type: str = Field(
        pattern="^(crop_loss|medical_emergency|job_loss|housing_damage|food_crisis|family_bereavement|disability_support|water_shortage)$"
    )
    state: Optional[str] = Field(default=None, max_length=60)
    language: str = Field(default="en", pattern="^(en|mr|hi)$")


_EMERGENCY_SCHEME_CODES = {
    "crop_loss": ["IN-PMFBY", "IN-PM-KISAN", "MH-NSMNY", "IN-KCC"],
    "medical_emergency": ["IN-PMJAY", "MH-MJPJAY", "IN-PMMVY"],
    "job_loss": ["IN-MGNREGA", "IN-ESHRAM", "IN-SKILL-INDIA", "IN-PMMY", "IN-PMEGP"],
    "housing_damage": ["IN-PMAY-G", "MH-RAMAI-AWAS"],
    "food_crisis": ["IN-ONORC"],
    "family_bereavement": ["MH-SGNAY", "IN-NSAP"],
    "disability_support": ["IN-UDID", "IN-NSAP", "MH-SGNAY"],
    "water_shortage": ["IN-JJM"],
}

_EMERGENCY_GUIDANCE = {
    "en": {
        "crop_loss": {
            "title": "Crop Loss / Flood / Drought Support",
            "steps": [
                "Document crop damage with timestamped photos and notify your insurer/bank or Agriculture Officer promptly.",
                "Keep your 7/12 land record, Aadhaar, and bank passbook ready.",
                "Check PMFBY claim reporting options on pmfby.gov.in (helpline listed in scheme details).",
            ],
            "gap_note": "Dedicated NDRF/SDRF state calamity compensation grants are not yet loaded in GramSetu. Verify disaster notifications with your District Collector or Tehsil office.",
        },
        "medical_emergency": {
            "title": "Medical Emergency & Hospitalization",
            "steps": [
                "Check if the hospital is empanelled under Ayushman Bharat PM-JAY or MJPJAY.",
                "Visit the Arogyamitra desk at the empanelled hospital with Aadhaar and Ration Card for cashless pre-authorization.",
            ],
            "gap_note": "Always confirm emergency bed/empanelment availability directly with the hospital.",
        },
        "job_loss": {
            "title": "Sudden Job Loss / Livelihood Disruption",
            "steps": [
                "Rural households can request wage work via a Gram Panchayat MGNREGA Job Card.",
                "Unorganised workers (16–59) can register on e-Shram for social security linkage.",
            ],
            "gap_note": "Eligibility for skill or credit support depends on bank/agency verification.",
        },
        "housing_damage": {
            "title": "House Damage / Shelter Crisis",
            "steps": [
                "Report severe house damage to your Gram Panchayat / Tehsil office and photograph the damage.",
                "Review PMAY-G or Ramai Awas Yojana eligibility for pucca housing support.",
            ],
            "gap_note": "Immediate emergency shelter/disaster relief funds (SDRF) are not yet loaded in GramSetu; contact your local Disaster Management Authority.",
        },
        "food_crisis": {
            "title": "Food Security / Ration Support",
            "steps": [
                "Carry your Aadhaar-seeded Ration Card to any Fair Price Shop under One Nation One Ration Card (ONORC).",
                "Contact the state food portal / Tehsil office if your card needs updating.",
            ],
            "gap_note": "State-specific emergency food packets are not tracked in GramSetu.",
        },
        "family_bereavement": {
            "title": "Loss of Breadwinner / Destitute Support",
            "steps": [
                "Prepare death certificate, Aadhaar, income certificate, and bank passbook.",
                "Apply through Setu / Aaple Sarkar Kendra or Tehsil office for applicable widow/destitute pension schemes.",
            ],
            "gap_note": "Verify exact district verification steps before applying.",
        },
        "disability_support": {
            "title": "Disability Certification & Support",
            "steps": [
                "Apply online on Swavlamban (UDID) portal for standardized disability certification.",
                "Keep medical records and Aadhaar ready for hospital board assessment.",
            ],
            "gap_note": "Assistive-device camps vary by district and are not yet tracked here.",
        },
        "water_shortage": {
            "title": "Rural Drinking Water Access",
            "steps": [
                "Contact your Gram Panchayat / Village Water and Sanitation Committee (VWSC).",
                "Check village Har Ghar Jal status on jaljeevanmission.gov.in.",
            ],
            "gap_note": "Emergency water-tanker requests are handled locally by the Tehsil / Zilla Parishad.",
        },
    },
    "mr": {
        "crop_loss": {
            "title": "पीक नुकसान / पूर / दुष्काळ सहाय्य",
            "steps": [
                "पिकांच्या नुकसानीचे फोटो काढा आणि तात्काळ कृषी अधिकारी, बँक किंवा विमा कंपनीला कळवा.",
                "७/१२ उतारा, आधार कार्ड आणि बँक पासबुक तयार ठेवा.",
                "pmfby.gov.in वर पीक विमा दाव्याची प्रक्रिया तपासा.",
            ],
            "gap_note": "NDRF/SDRF च्या आपत्ती अनुदान नोंदी सध्या GramSetu मध्ये नाहीत. कृपया तहसील किंवा जिल्हाधिकारी कार्यालयातून अधिकृत माहिती घ्या.",
        },
        "medical_emergency": {
            "title": "वैद्यकीय आणीबाणी व उपचार",
            "steps": [
                "रुग्णालय आयुष्मान भारत (PM-JAY) किंवा MJPJAY अंतर्गत संलग्न आहे का ते तपासा.",
                "आधार कार्ड व रेशन कार्डसह रुग्णालयातील आरोग्यमित्र कक्षाशी संपर्क साधा.",
            ],
            "gap_note": "खाटांची व उपचारांची उपलब्धता थेट रुग्णालयात तपासा.",
        },
        "job_loss": {
            "title": "अचानक रोजगार गमावणे / उपजीविका संकट",
            "steps": [
                "ग्रामीण कुटुंबे ग्रामपंचायतीकडे मनरेगा जॉब कार्डद्वारे कामाची मागणी करू शकतात.",
                "असंघटित कामगार (१६–५९ वय) ई-श्रम पोर्टलवर नोंदणी करू शकतात.",
            ],
            "gap_note": "कौशल्य किंवा कर्ज सहाय्यासाठी अधिकृत पडताळणी आवश्यक आहे.",
        },
        "housing_damage": {
            "title": "घर नुकसान / निवारा संकट",
            "steps": [
                "नुकसानीचे फोटो काढून ग्रामपंचायत किंवा तहसील कार्यालयात कळवा.",
                "पक्क्या घरासाठी PMAY-G किंवा रमाई आवास योजनेची पात्रता तपासा.",
            ],
            "gap_note": "तातडीची SDRF आपत्ती मदत GramSetu मध्ये नोंदवलेली नाही; स्थानिक प्रशासनाशी संपर्क साधा.",
        },
        "food_crisis": {
            "title": "अन्न सुरक्षा / रेशन मदत",
            "steps": [
                "एक राष्ट्र एक रेशन कार्ड (ONORC) अंतर्गत आधार लिंक रेशन कार्ड कोणत्याही स्वस्त धान्य दुकानात वापरा.",
                "कार्ड अपडेटसाठी तहसील किंवा राज्य अन्न पोर्टलशी संपर्क साधा.",
            ],
            "gap_note": "स्थानिक आपत्कालीन अन्न किट योजना येथे नोंदवलेल्या नाहीत.",
        },
        "family_bereavement": {
            "title": "कुटुंबप्रमुखाचे निधन / निराधार सहाय्य",
            "steps": [
                "मृत्यू प्रमाणपत्र, आधार, उत्पन्न प्रमाणपत्र आणि बँक पासबुक तयार ठेवा.",
                "विधवा किंवा निराधार पेन्शनसाठी आपले सरकार केंद्र / तहसील कार्यालयात अर्ज करा.",
            ],
            "gap_note": "जिल्हास्तरीय पडताळणी अटी अर्ज करण्यापूर्वी तपासा.",
        },
        "disability_support": {
            "title": "दिव्यांग प्रमाणपत्र व सहाय्य",
            "steps": [
                "स्वावलंबन (UDID) पोर्टलवर दिव्यांग ओळखपत्रासाठी ऑनलाइन अर्ज करा.",
                "तपासणीसाठी वैद्यकीय कागदपत्रे व आधार कार्ड तयार ठेवा.",
            ],
            "gap_note": "साधन-साहित्य शिबिरे जिल्ह्यानुसार बदलतात.",
        },
        "water_shortage": {
            "title": "ग्रामीण पिण्याचे पाणी टंचाई",
            "steps": [
                "ग्रामपंचायत / ग्राम पाणीपुरवठा व स्वच्छता समितीशी संपर्क साधा.",
                "jaljeevanmission.gov.in वर तुमच्या गावाची स्थिती पहा.",
            ],
            "gap_note": "तातडीचे पाण्याचे टँकर तहसील / जिल्हा परिषदेमार्फत दिले जातात.",
        },
    },
    "hi": {
        "crop_loss": {
            "title": "फसल नुकसान / बाढ़ / सूखा सहायता",
            "steps": [
                "फसल नुकसान की फोटो सुरक्षित रखें और तुरंत कृषि अधिकारी, बैंक या बीमा पोर्टल को सूचित करें।",
                "भूमि रिकॉर्ड (7/12/खसरा), आधार और बैंक पासबुक तैयार रखें।",
                "pmfby.gov.in पर दावा रिपोर्टिंग विकल्प देखें।",
            ],
            "gap_note": "NDRF/SDRF राज्य आपदा अनुदान रिकॉर्ड अभी GramSetu में उपलब्ध नहीं हैं। कृपया जिला कलेक्टर या तहसील कार्यालय से पुष्टि करें।",
        },
        "medical_emergency": {
            "title": "चिकित्सा आपातकाल व अस्पताल सहायता",
            "steps": [
                "जाँचें कि अस्पताल आयुष्मान भारत PM-JAY या MJPJAY के अंतर्गत सूचीबद्ध है या नहीं।",
                "कैशलेस पूर्व-अनुमति के लिए आधार व राशन कार्ड के साथ अस्पताल के आरोग्यमित्र डेस्क से संपर्क करें।",
            ],
            "gap_note": "आपातकालीन उपलब्धता सीधे अस्पताल से सत्यापित करें।",
        },
        "job_loss": {
            "title": "अचानक रोज़गार संकट / आजीविका सहायता",
            "steps": [
                "ग्रामीण परिवार ग्राम पंचायत में मनरेगा जॉब कार्ड से काम माँग सकते हैं।",
                "असंगठित कामगार (16–59 वर्ष) ई-श्रम पोर्टल पर पंजीकरण कर सकते हैं।",
            ],
            "gap_note": "कौशल प्रशिक्षण या ऋण स्वीकृति संबंधित एजेंसी/बैंक के सत्यापन पर निर्भर करती है।",
        },
        "housing_damage": {
            "title": "मकान क्षति / आश्रय सहायता",
            "steps": [
                "क्षति की फोटो लेकर ग्राम पंचायत या तहसील कार्यालय को सूचना दें।",
                "पक्के आवास के लिए PMAY-G या रमाई आवास योजना की पात्रता देखें।",
            ],
            "gap_note": "तत्काल SDRF आपदा राहत राशि GramSetu में दर्ज नहीं है; स्थानीय प्रशासन से संपर्क करें।",
        },
        "food_crisis": {
            "title": "खाद्य सुरक्षा / राशन सहायता",
            "steps": [
                "ONORC के तहत आधार से जुड़े राशन कार्ड का किसी भी उचित मूल्य दुकान पर उपयोग करें।",
                "सुधार या नए कार्ड के लिए राज्य खाद्य पोर्टल/तहसील कार्यालय जाएँ।",
            ],
            "gap_note": "स्थानीय आपातकालीन राशन किट कार्यक्रम यहाँ दर्ज नहीं हैं।",
        },
        "family_bereavement": {
            "title": "कमाने वाले सदस्य के निधन पर सहायता",
            "steps": [
                "मृत्यु प्रमाणपत्र, आधार, आय प्रमाणपत्र और बैंक पासबुक तैयार रखें।",
                "विधवा/निराधार पेंशन योजनाओं के लिए तहसील या सेवा केंद्र पर आवेदन करें।",
            ],
            "gap_note": "आवेदन से पहले जिला-स्तरीय पात्रता शर्तों की पुष्टि करें।",
        },
        "disability_support": {
            "title": "दिव्यांग प्रमाणपत्र व सहायता",
            "steps": [
                "स्वावलंबन (UDID) पोर्टल पर ऑनलाइन आवेदन करें।",
                "चिकित्सा जांच के लिए पुराने रिकॉर्ड और आधार तैयार रखें।",
            ],
            "gap_note": "सहायक उपकरण शिविरों की जानकारी जिले के अनुसार बदलती है।",
        },
        "water_shortage": {
            "title": "ग्रामीण पेयजल संकट",
            "steps": [
                "अपनी ग्राम पंचायत / ग्राम जल एवं स्वच्छता समिति (VWSC) से संपर्क करें।",
                "jaljeevanmission.gov.in पर अपने गाँव की स्थिति देखें।",
            ],
            "gap_note": "आपातकालीन टैंकर सहायता तहसील/जिला प्रशासन द्वारा संचालित होती है।",
        },
    },
}


@router.post("/family-benefits")
def analyze_family_benefits(
    payload: FamilyBenefitRequest,
    db: Session = Depends(get_db),
):
    """Family Benefit Intelligence: maps real PostgreSQL schemes across household members."""
    from scheme_intelligence.eligibility_engine import evaluate_eligibility
    from scheme_intelligence.restriction_checker import check_restrictions

    bundles = load_scheme_bundle(db, include_unverified=True)
    member_results = []
    scheme_map: dict = {}

    for m in payload.members:
        profile = {
            "age": m.age,
            "gender": m.gender.lower() if m.gender else None,
            "occupation": m.occupation.lower() if m.occupation else None,
            "state": m.state,
            "annual_income": m.annual_income,
            "is_farmer": bool(m.is_farmer) or (m.occupation or "").lower() == "farmer",
            "is_student": bool(m.is_student) or (m.occupation or "").lower() == "student",
        }
        matched_for_member = []
        for b in bundles:
            ev = evaluate_eligibility(profile, b)
            rest = check_restrictions(profile, b)
            if not rest["allowed"] or ev.get("failed_rules"):
                continue
            # Only surface schemes where either at least one rule matched OR state/All-India fits cleanly with non-specific open criteria
            if not ev.get("matched_rules") and b.get("eligibility"):
                continue
            matched_for_member.append({
                "scheme_id": b["scheme_id"],
                "scheme_code": b.get("scheme_code"),
                "scheme_name": b["scheme_name"],
                "scheme_category": b.get("scheme_category"),
                "state": b.get("state") or "All India",
                "benefit_amount": b.get("benefit_amount"),
                "benefit_frequency": b.get("benefit_frequency"),
                "scheme_status": b.get("scheme_status"),
                "matched_rules": ev.get("matched_rules", []),
                "official_info_url": b.get("official_info_url") or b.get("official_source"),
                "application_portal_url": b.get("application_portal_url") or b.get("application_url"),
                "direct_form_url": b.get("direct_form_url"),
            })
            entry = scheme_map.setdefault(b["scheme_id"], {
                "scheme_id": b["scheme_id"],
                "scheme_code": b.get("scheme_code"),
                "scheme_name": b["scheme_name"],
                "scheme_category": b.get("scheme_category"),
                "benefit_amount": b.get("benefit_amount"),
                "benefit_frequency": b.get("benefit_frequency"),
                "scheme_status": b.get("scheme_status"),
                "members": [],
                "official_info_url": b.get("official_info_url") or b.get("official_source"),
                "application_portal_url": b.get("application_portal_url") or b.get("application_url"),
                "direct_form_url": b.get("direct_form_url"),
            })
            entry["members"].append(m.label)

        member_results.append({
            "label": m.label,
            "relation": m.relation,
            "matched_count": len(matched_for_member),
            "schemes": matched_for_member[:6],
        })

    # Detect tracked relationships between household-matched schemes (never invent compatibility)
    matched_ids = set(scheme_map.keys())
    relationships = []
    for b in bundles:
        if b["scheme_id"] not in matched_ids:
            continue
        for rel in b.get("relationships", []):
            tgt_id = rel.get("target_scheme_id")
            if tgt_id in matched_ids:
                relationships.append({
                    "source_scheme": b["scheme_name"],
                    "target_scheme": scheme_map[tgt_id]["scheme_name"],
                    "relationship_type": rel.get("type"),
                    "verification_status": rel.get("verification_status"),
                    "explanation": rel.get("explanation"),
                })

    # Compute transparent preliminary sum ONLY from schemes with explicit numeric yearly/monthly figures (shown separately)
    known_annual_items = []
    for s in scheme_map.values():
        amt = s.get("benefit_amount")
        freq = s.get("benefit_frequency")
        if isinstance(amt, (int, float)) and amt > 0 and freq in ("yearly", "monthly"):
            annual_val = amt * 12 if freq == "monthly" else amt
            known_annual_items.append({"scheme_name": s["scheme_name"], "annual_recorded": annual_val})

    return {
        "total_members": len(payload.members),
        "total_unique_schemes": len(scheme_map),
        "member_results": member_results,
        "household_schemes": list(scheme_map.values())[:15],
        "tracked_relationships": relationships,
        "known_recorded_annual_benefits": known_annual_items,
        "verification_notice": (
            "Preliminary household overview based on under-verification GramSetu records. "
            "Amounts shown are only recorded scheme figures (non-guaranteed); "
            "always verify combined eligibility with official authorities."
        ),
    }


@router.post("/emergency-discovery")
def discover_emergency_benefits(
    payload: EmergencyDiscoveryRequest,
    db: Session = Depends(get_db),
):
    """Disaster & Emergency Benefit Discovery grounded in real PostgreSQL schemes."""
    lang_map = _EMERGENCY_GUIDANCE.get(payload.language, _EMERGENCY_GUIDANCE["en"])
    guide = lang_map[payload.emergency_type]
    target_codes = _EMERGENCY_SCHEME_CODES.get(payload.emergency_type, [])

    bundles = load_scheme_bundle(db, include_unverified=True)
    matched = [b for b in bundles if b.get("scheme_code") in target_codes]
    if payload.state:
        st_low = payload.state.strip().casefold()
        matched = [b for b in matched if not b.get("state") or b["state"].casefold() == st_low]

    matched.sort(key=lambda b: target_codes.index(b["scheme_code"]) if b.get("scheme_code") in target_codes else 99)

    return {
        "emergency_type": payload.emergency_type,
        "title": guide["title"],
        "immediate_steps": guide["steps"],
        "gap_notice": guide["gap_note"],
        "schemes": [
            {
                "scheme_id": b["scheme_id"],
                "scheme_code": b.get("scheme_code"),
                "scheme_name": b["scheme_name"],
                "scheme_category": b.get("scheme_category"),
                "state": b.get("state") or "All India",
                "description": b.get("description"),
                "scheme_status": b.get("scheme_status"),
                "documents": [d["name"] for d in b.get("documents", []) if d.get("name")],
                "official_info_url": b.get("official_info_url") or b.get("official_source"),
                "application_portal_url": b.get("application_portal_url") or b.get("application_url"),
                "direct_form_url": b.get("direct_form_url"),
            }
            for b in matched
        ],
    }


@router.get("/{scheme_id}", response_model=SchemeResponse)
def get_scheme(
    scheme_id: UUID,
    include_unverified: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    allowed = VISIBLE_SCHEME_STATUSES if include_unverified else ("active",)
    scheme = (
        db.query(Scheme)
        .filter(
            Scheme.scheme_id == scheme_id,
            Scheme.scheme_status.in_(allowed),
        )
        .first()
    )

    if not scheme:
        raise HTTPException(
            status_code=404,
            detail="Scheme not found.",
        )

    return format_scheme(scheme)


@router.get("/{scheme_id}/details")
def get_scheme_details(
    scheme_id: UUID,
    include_unverified: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    bundles = load_scheme_bundle(
        db,
        scheme_ids=[scheme_id],
        include_unverified=include_unverified,
    )
    if not bundles:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    bundle = bundles[0]
    if not include_unverified and not bundle["is_verified"]:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    return bundle
