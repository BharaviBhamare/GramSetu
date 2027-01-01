"""
GramSetu AI - RAG Grounded Response Generator

Supports env-configured external AI providers (Gemini or OpenAI REST API,
no hardcoded keys). When no AI provider is configured, produces an honest,
source-grounded response strictly from retrieved excerpts and never fabricates
government scheme rules or eligibility claims.
"""

import json
import os
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request


_LANGUAGE_LABELS = {
    "en": "English",
    "mr": "Marathi",
    "hi": "Hindi",
}


def _call_gemini(prompt: str, api_key: str) -> str:
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 600},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError("AI provider returned no candidates.")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    if not text:
        raise RuntimeError("AI provider returned empty text.")
    return text


def _call_openai(prompt: str, api_key: str) -> str:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1") + "/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are GramSetu, a rural citizen benefit assistant. "
                    "Answer strictly from the provided verified context. "
                    "Never invent government schemes, amounts, or eligibility rules."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.2,
        "max_tokens": 600,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("AI provider returned no choices.")
    text = (choices[0].get("message") or {}).get("content", "").strip()
    if not text:
        raise RuntimeError("AI provider returned empty text.")
    return text


def generate_grounded_response(
    query: str,
    context_text: str,
    citations: List[Dict[str, Any]],
    language: str = "en",
    user_context_summary: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate an answer grounded exclusively in retrieved context."""
    lang = language if language in _LANGUAGE_LABELS else "en"
    lang_name = _LANGUAGE_LABELS[lang]

    if not context_text or not context_text.strip():
        no_source_messages = {
            "en": (
                "I could not find relevant verified information in the indexed "
                "GramSetu sources for your question. Please verify on the official "
                "government portal or upload relevant documents to Document Studio."
            ),
            "mr": (
                "तुमच्या प्रश्नासाठी सध्या उपलब्ध GramSetu स्रोतांमध्ये संबंधित पडताळलेली "
                "माहिती आढळली नाही. कृपया अधिकृत सरकारी पोर्टलवर तपासा किंवा संबंधित "
                "कागदपत्रे Document Studio मध्ये अपलोड करा."
            ),
            "hi": (
                "आपके प्रश्न के लिए वर्तमान में उपलब्ध GramSetu स्रोतों में संबंधित "
                "सत्यापित जानकारी नहीं मिली। कृपया आधिकारिक सरकारी पोर्टल पर जाँच करें "
                "या संबंधित दस्तावेज़ Document Studio में अपलोड करें।"
            ),
        }
        return {
            "success": True,
            "grounded": False,
            "provider": "none",
            "answer": no_source_messages[lang],
            "citations": [],
        }

    provider = os.getenv("AI_PROVIDER", "").strip().lower()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()

    prompt = (
        f"Respond in {lang_name}.\n"
        "Use ONLY the facts inside SOURCES below. Do NOT invent scheme names, "
        "amounts, deadlines, or eligibility criteria. Cite source numbers like [1]. "
        "If SOURCES do not answer the question, state that clearly.\n\n"
    )
    if user_context_summary:
        prompt += f"USER PROFILE CONTEXT:\n{user_context_summary}\n\n"
    prompt += f"SOURCES:\n{context_text}\n\nQUESTION:\n{query}\n"

    try:
        if provider == "gemini" or (not provider and gemini_key):
            if not gemini_key:
                raise RuntimeError("GEMINI_API_KEY is not configured.")
            answer = _call_gemini(prompt, gemini_key)
            return {
                "success": True,
                "grounded": True,
                "provider": "gemini",
                "model": os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
                "answer": answer,
                "citations": citations,
            }

        if provider == "openai" or (not provider and openai_key):
            if not openai_key:
                raise RuntimeError("OPENAI_API_KEY is not configured.")
            answer = _call_openai(prompt, openai_key)
            return {
                "success": True,
                "grounded": True,
                "provider": "openai",
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                "answer": answer,
                "citations": citations,
            }
    except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError) as exc:
        return {
            "success": False,
            "grounded": True,
            "provider": provider or "external",
            "error": f"AI provider unavailable: {exc}",
            "answer": None,
            "citations": citations,
        }

    # Honest extractive fallback when no LLM API key is configured
    headers = {
        "en": "Based on available GramSetu indexed sources (confirm final details on official portals):",
        "mr": "उपलब्ध GramSetu स्रोतांमधील संबंधित माहिती (अंतिम तपशील अधिकृत पोर्टलवर तपासा):",
        "hi": "उपलब्ध GramSetu स्रोतों से संबंधित जानकारी (अंतिम विवरण आधिकारिक पोर्टल पर जाँचें):",
    }
    snippet = context_text.strip()
    if len(snippet) > 900:
        snippet = snippet[:900].rsplit(" ", 1)[0] + "..."

    return {
        "success": True,
        "grounded": True,
        "provider": "extractive_rag",
        "model": "source_extract_v1",
        "answer": f"{headers[lang]}\n\n{snippet}",
        "citations": citations,
    }
