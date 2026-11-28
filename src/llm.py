import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

MAX_RETRIES = 4


class LLMError(RuntimeError):
    """The LLM call failed after retries or the provider is misconfigured."""


def _gemini(system, user, temperature, max_tokens):
    from google import genai
    from google.genai import types

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise LLMError("GEMINI_API_KEY is not set (see .env.example)")
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=user,
        config=types.GenerateContentConfig(
            system_instruction=system, temperature=temperature, max_output_tokens=max_tokens
        ),
    )
    if not response.text:
        raise LLMError(f"empty response (finish reason: {response.candidates[0].finish_reason if response.candidates else 'none'})")
    return response.text.strip()


def _ollama(system, user, temperature, max_tokens):
    """Local model served by Ollama (https://ollama.com). Free and offline, but slow on CPU-only machines."""
    url = os.environ.get("OLLAMA_URL", "http://localhost:11434")
    response = requests.post(
        f"{url}/api/chat",
        json={
            "model": os.environ.get("OLLAMA_MODEL", "qwen2.5:3b"),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens},
        },
        timeout=600,
    )
    response.raise_for_status()
    return response.json()["message"]["content"].strip()


PROVIDERS = {"gemini": _gemini, "ollama": _ollama}


def generate(system, user, temperature=0.0, max_tokens=1024):
    """Single entry point for every LLM call; the provider comes from LLM_PROVIDER.

    Retries with exponential backoff because free tiers rate-limit (HTTP 429) and servers occasionally fail.
    temperature=0 keeps answers as repeatable as possible, which matters for evaluation.

    Returns:
        The model's reply as a string. Raises LLMError if all attempts fail.
    """
    name = os.environ.get("LLM_PROVIDER", "gemini")
    if name not in PROVIDERS:
        raise LLMError(f"unknown LLM_PROVIDER '{name}' (available: {', '.join(PROVIDERS)})")
    for attempt in range(MAX_RETRIES):
        try:
            return PROVIDERS[name](system, user, temperature, max_tokens)
        except LLMError:
            raise
        except Exception as error:
            if attempt == MAX_RETRIES - 1:
                raise LLMError(f"{name} call failed after {MAX_RETRIES} attempts: {error}") from error
            time.sleep(2**attempt * 2)
