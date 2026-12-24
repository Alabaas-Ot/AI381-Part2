import os

import httpx


class LLMUnavailable(Exception):
    pass


async def chat_with_llm(
    messages: list[dict],
    tools: list[dict] | None = None,
) -> dict:

    base_url = os.getenv(
        "OLLAMA_BASE_URL",
        "http://127.0.0.1:11434",
    )

    model = os.getenv("OLLAMA_MODEL")

    if not model:
        raise LLMUnavailable("OLLAMA_MODEL is not configured.")

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0,
            "num_predict": 1024,
        },
    }

    if tools:
        payload["tools"] = tools

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{base_url.rstrip('/')}/api/chat",
                json=payload,
            )
            response.raise_for_status()

        result = response.json()

        if not isinstance(result, dict):
            raise ValueError("Invalid Ollama response.")

        if not isinstance(result.get("message"), dict):
            raise ValueError("Missing assistant message.")

        return result

    except (httpx.HTTPError, ValueError):
        raise LLMUnavailable("Ollama service unavailable.") from None