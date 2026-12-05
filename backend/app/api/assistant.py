"""AGSIS - AI Chat Assistant Router"""
import logging
import uuid
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.schemas import ChatRequest, ChatResponse
from app.core.security import get_current_user_id
from app.core.config import settings

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])
logger = logging.getLogger("agsis.api.assistant")

# In-memory conversation store (use Redis in production)
_conversations: dict = {}

CHAT_DISCLAIMER = (
    "AGSIS AI Assistant provides guidance based on publicly available scheme information. "
    "This is not official government advice. Always verify with the official scheme portal."
)


async def _get_llm_response(
    message: str,
    conversation_history: List[dict],
    language: str,
    context: Optional[dict] = None,
) -> str:
    """Get response from configured LLM provider."""
    if not settings.llm_available:
        return _fallback_response(message, language)

    try:
        if settings.LLM_PROVIDER == "google":
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(
                model=settings.LLM_MODEL,
                google_api_key=settings.LLM_API_KEY,
                temperature=0.3,
            )
        elif settings.LLM_PROVIDER == "openai":
            from langchain_openai import ChatOpenAI
            llm = ChatOpenAI(
                model=settings.LLM_MODEL,
                api_key=settings.LLM_API_KEY,
                temperature=0.3,
            )
        elif settings.LLM_PROVIDER == "anthropic":
            from langchain_anthropic import ChatAnthropic
            llm = ChatAnthropic(
                model=settings.LLM_MODEL,
                api_key=settings.LLM_API_KEY,
                temperature=0.3,
            )
        else:
            return _fallback_response(message, language)

        from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

        lang_instruction = {
            "hi": "Respond in Hindi (Devanagari script). Keep responses clear and simple.",
            "mr": "Respond in Marathi (Devanagari script). Keep responses clear and simple.",
        }.get(language, "Respond in English. Keep responses clear and concise.")

        system_prompt = f"""You are AGSIS Assistant — an AI guide helping Indian citizens discover government welfare schemes.

{lang_instruction}

STRICT RULES:
1. Only discuss government welfare schemes, eligibility, documents and application procedures.
2. NEVER fabricate scheme names, benefit amounts, deadlines or eligibility conditions.
3. NEVER claim that you can submit applications or guarantee eligibility.
4. ALWAYS remind users to verify with official portals.
5. If you don't know something, say so clearly. Do not guess.
6. When asked about Aadhaar, bank accounts or sensitive information, explain why they may be needed but never ask for actual numbers.
7. The final eligibility decision rests with the government authority, not AGSIS.

Context: {context or 'No citizen profile context available.'}
"""

        messages = [SystemMessage(content=system_prompt)]
        for msg in conversation_history[-8:]:  # Last 8 messages for context
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=message))

        response = await llm.ainvoke(messages)
        return response.content

    except Exception as e:
        logger.error(f"[ChatAPI] LLM error: {e}")
        return _fallback_response(message, language)


def _fallback_response(message: str, language: str) -> str:
    """Deterministic fallback when LLM is unavailable."""
    msg_lower = message.lower()

    responses_en = {
        "scholarship": (
            "Several scholarship schemes are available for Indian students. "
            "Key ones include:\n"
            "• National Scholarship Portal (scholarships.gov.in) — post-matric and pre-matric scholarships for SC/ST students\n"
            "• Central Sector Scheme — for students in top 20 percentile of Class 12\n"
            "• MP Vikramaditya Scheme — for MP students with 60%+ in Class 12\n\n"
            "Please complete your profile to get personalized recommendations. "
            "Always verify eligibility at the official portal."
        ),
        "farmer": (
            "Key schemes for farmers include:\n"
            "• PM-KISAN — ₹6,000/year income support for small farmers\n"
            "• PM Fasal Bima Yojana — crop insurance\n"
            "• Soil Health Card scheme\n\n"
            "Complete your profile for personalized scheme recommendations."
        ),
        "health": (
            "Key health schemes include:\n"
            "• Ayushman Bharat (PMJAY) — ₹5 lakh/year health coverage for eligible families\n"
            "• Pradhan Mantri Suraksha Bima Yojana — ₹2 lakh accident insurance at ₹20/year\n\n"
            "Check eligibility at pmjay.gov.in"
        ),
        "document": (
            "Common documents required for most schemes:\n"
            "• Aadhaar Card\n"
            "• Income Certificate (from competent authority)\n"
            "• Domicile/Residence Proof\n"
            "• Bank Account Details\n"
            "• Caste Certificate (if applicable)\n\n"
            "Exact requirements vary by scheme. Use the Document Checklist feature for scheme-specific lists."
        ),
    }

    for keyword, response in responses_en.items():
        if keyword in msg_lower:
            if language == "hi":
                return f"[हिंदी समर्थन के लिए LLM API key कॉन्फ़िगर करें]\n\n{response}"
            return response

    if language == "en":
        return (
            "I can help you discover government schemes, check eligibility, understand required documents "
            "and get application guidance. Please:\n"
            "1. Complete your profile for personalized recommendations\n"
            "2. Use 'Discover Schemes' to find relevant schemes\n"
            "3. Run the full AI assessment for detailed eligibility analysis\n\n"
            "What would you like to know about?"
        )
    elif language == "hi":
        return (
            "मैं आपको सरकारी योजनाओं की जानकारी, पात्रता और आवेदन प्रक्रिया में मदद कर सकता हूं। "
            "कृपया अपना प्रोफाइल पूरा करें और 'योजनाएं खोजें' पर क्लिक करें।"
        )
    else:
        return (
            "मी तुम्हाला सरकारी योजनांची माहिती, पात्रता आणि अर्ज प्रक्रियेत मदत करू शकतो. "
            "कृपया तुमची प्रोफाइल पूर्ण करा."
        )


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """AI assistant chat endpoint."""
    session_id = request.session_id or str(uuid.uuid4())

    if session_id not in _conversations:
        _conversations[session_id] = []

    history = _conversations[session_id]

    response_text = await _get_llm_response(
        message=request.message,
        conversation_history=history,
        language=request.language,
    )

    # Update history
    history.append({"role": "user", "content": request.message})
    history.append({"role": "assistant", "content": response_text})

    # Keep last 20 messages
    _conversations[session_id] = history[-20:]

    return ChatResponse(
        response=response_text,
        language=request.language,
        session_id=session_id,
        sources=[],
        suggested_schemes=[],
        disclaimer=CHAT_DISCLAIMER,
    )


@router.get("/history")
async def get_history(
    session_id: str,
    user_id: str = Depends(get_current_user_id),
):
    """Get conversation history for a session."""
    return {
        "session_id": session_id,
        "messages": _conversations.get(session_id, []),
    }
