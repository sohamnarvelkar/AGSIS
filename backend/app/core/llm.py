"""
AGSIS - Configurable LLM Provider & LangSmith Observability Utilities
Supports Google Gemini, OpenAI, Anthropic, or compatible local endpoints.
"""
import logging
from typing import Optional, Type, TypeVar
from pydantic import BaseModel

from app.core.config import settings

logger = logging.getLogger("agsis.core.llm")

T = TypeVar("T", bound=BaseModel)


def get_llm(temperature: float = 0.2):
    """
    Instantiate the configured LangChain chat model.
    Returns None if LLM_API_KEY is not configured or provider package is unavailable.
    """
    if not settings.llm_available:
        return None

    provider = (settings.LLM_PROVIDER or "google").lower()
    try:
        if provider == "google":
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model=settings.LLM_MODEL,
                google_api_key=settings.LLM_API_KEY,
                temperature=temperature,
                max_retries=1,
            )
        elif provider == "openai":
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=settings.LLM_MODEL,
                api_key=settings.LLM_API_KEY,
                temperature=temperature,
                max_retries=1,
            )
        elif provider == "anthropic":
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(
                model=settings.LLM_MODEL,
                api_key=settings.LLM_API_KEY,
                temperature=temperature,
                max_retries=1,
            )
        elif provider == "local":
            from langchain_community.chat_models import ChatOllama
            return ChatOllama(
                model=settings.LLM_MODEL,
                temperature=temperature,
            )
        else:
            logger.warning(f"Unsupported LLM_PROVIDER: {provider}")
            return None
    except Exception as e:
        logger.warning(f"Failed to initialize LLM provider '{provider}': {e}")
        return None


def invoke_structured_llm(
    schema: Type[T],
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.1,
) -> Optional[T]:
    """
    Invoke the configured LLM with a Pydantic structured output schema.
    Returns the validated Pydantic instance, or None if unavailable/failed.
    """
    llm = get_llm(temperature=temperature)
    if llm is None:
        return None

    try:
        from langchain_core.messages import SystemMessage, HumanMessage
        structured = llm.with_structured_output(schema)
        result = structured.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ])
        if isinstance(result, schema):
            return result
        if isinstance(result, dict):
            return schema.model_validate(result)
        return None
    except Exception as e:
        logger.warning(f"Structured LLM call failed ({schema.__name__}): {e}")
        return None


def is_langsmith_enabled() -> bool:
    """Return True if LangSmith tracing is enabled and configured."""
    return bool(settings.LANGSMITH_TRACING and settings.LANGSMITH_API_KEY)


def get_langsmith_client():
    """Return a LangSmith Client if tracing is enabled, else None."""
    if not is_langsmith_enabled():
        return None
    try:
        from langsmith import Client
        return Client(
            api_key=settings.LANGSMITH_API_KEY,
            api_url=settings.LANGSMITH_ENDPOINT,
        )
    except Exception as e:
        logger.warning(f"LangSmith client unavailable: {e}")
        return None


def redact_profile_for_logging(profile: dict) -> dict:
    """Return a redacted copy of profile suitable for logs/traces."""
    if not isinstance(profile, dict):
        return {}
    sensitive_keys = {"aadhaar", "aadhaar_number", "bank_account", "pan", "phone", "mobile", "email", "full_name"}
    return {
        k: ("***REDACTED***" if k.lower() in sensitive_keys else v)
        for k, v in profile.items()
    }
