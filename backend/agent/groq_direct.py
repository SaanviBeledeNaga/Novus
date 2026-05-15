from groq import Groq
import logging
import asyncio
from backend.config import get_settings

logger = logging.getLogger(__name__)

def generate_groq_response(messages: list[dict], model: str = None):
    """
    Directly connects to Groq Cloud for non-streaming responses.
    """
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)
    target_model = model or settings.llm_model
    
    try:
        response = client.chat.completions.create(
            model=target_model,
            messages=messages,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"❌ [GROQ ERROR] {e}")
        raise e

async def stream_groq_response(messages: list[dict]):
    """
    Async generator for streaming Groq responses.
    """
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)
    
    try:
        stream = client.chat.completions.create(
            model=settings.llm_model,
            messages=messages,
            temperature=settings.llm_temperature,
            max_tokens=settings.llm_max_tokens,
            stream=True
        )
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content
                # Artificial delay to make it feel "organic" but snappy
                # await asyncio.sleep(0.01) 
    except Exception as e:
        logger.error(f"❌ [GROQ STREAM ERROR] {e}")
        raise e
