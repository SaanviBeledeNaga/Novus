"""
backend/tools/summarizer.py — LLM-based summarization tool.

Condenses multiple retrieved context chunks into a short, readable summary.
Supports real LLM providers (OpenAI / Anthropic) and a fast mock mode.
"""
from __future__ import annotations

import logging
import textwrap

logger = logging.getLogger(__name__)

_SUMMARY_PROMPT = textwrap.dedent("""
You are a concise technical summarizer for an enterprise knowledge base.
Given the following retrieved context from internal documents and IT tickets,
produce a short, factual summary (3-5 sentences) that captures the key
information relevant to the user's question.

Always reference the source identifiers provided.
Do NOT add information not present in the context.

User question: {question}

Retrieved Context:
{context}

Summary:
""").strip()


def summarize(question: str, context: str) -> str:
    """
    Summarize the provided context with respect to the user's question.

    Args:
        question: The original user query.
        context:  The combined text from document + ticket retrieval.

    Returns:
        A concise summary string.
    """
    from backend.config import get_settings
    settings = get_settings()

    prompt = _SUMMARY_PROMPT.format(question=question, context=context[:4000])

    if settings.mock_llm or settings.llm_provider == "mock":
        return _mock_summarize(question, context)

    provider = settings.llm_provider.lower()
    if provider == "openai":
        return _openai_summarize(prompt, settings)
    elif provider == "anthropic":
        return _anthropic_summarize(prompt, settings)
    elif provider == "ollama":
        return _ollama_summarize(prompt, settings)
    elif provider == "groq":
        return _groq_summarize(prompt, settings)
    else:
        logger.warning("Unknown LLM provider '%s' — using mock.", provider)
        return _mock_summarize(question, context)


# ── Provider implementations ──────────────────────────────────────

def _openai_summarize(prompt: str, settings) -> str:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=settings.llm_temperature,
            max_tokens=512,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        logger.error("OpenAI summarization failed: %s", exc)
        return _mock_summarize("", prompt)


def _anthropic_summarize(prompt: str, settings) -> str:
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        message = client.messages.create(
            model=settings.llm_model,
            max_tokens=512,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text.strip()
    except Exception as exc:
        logger.error("Anthropic summarization failed: %s", exc)
        return _mock_summarize("", prompt)


def _ollama_summarize(prompt: str, settings) -> str:
    try:
        import requests
        response = requests.post(
            f"{settings.ollama_base_url}/api/generate",
            json={
                "model": settings.llm_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": settings.llm_temperature,
                }
            },
            timeout=60
        )
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except Exception as exc:
        logger.error("Ollama summarization failed: %s", exc)
        return _mock_summarize("", prompt)


def _groq_summarize(prompt: str, settings) -> str:
    try:
        from langchain_groq import ChatGroq
        llm = ChatGroq(
            groq_api_key=settings.groq_api_key,
            model_name=settings.llm_model,
            temperature=settings.llm_temperature,
        )
        response = llm.invoke(prompt)
        return response.content.strip()
    except Exception as exc:
        logger.error("Groq summarization failed: %s", exc)
        return _mock_summarize("", prompt)


def _mock_summarize(question: str, context: str) -> str:
    """Rule-based mock summarizer — no API required."""
    lines = [line.strip() for line in context.split("\n") if line.strip()]
    # Take first 3 non-empty lines as a stand-in summary
    snippet = " ".join(lines[:5])
    if len(snippet) > 500:
        snippet = snippet[:497] + "..."
    return (
        f"[Mock Summary] Based on the retrieved context, the following information "
        f"is relevant to your question: {snippet}"
    )
