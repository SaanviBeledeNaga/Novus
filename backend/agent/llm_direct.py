import requests
import logging
from backend.config import get_settings

logger = logging.getLogger(__name__)

def generate_ollama_response(prompt: str, model: str = "llama3"):
    """
    Directly connects to local Ollama server via REST API.
    Matches your Step 2 logic for maximum reliability.
    """
    settings = get_settings()
    url = f"{settings.ollama_base_url}/api/generate"
    
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": settings.llm_temperature,
            "num_predict": settings.llm_max_tokens
        }
    }
    
    try:
        logger.info("[OLLAMA] Connecting to %s...", url)
        response = requests.post(url, json=payload, timeout=90)
        response.raise_for_status()
        logger.info("[OLLAMA] Success! Response length: %d", len(response.json().get('response', '')))
        return response.json()["response"]
    except Exception as e:
        logger.error("Direct Ollama request failed: %s", e)
        raise e
