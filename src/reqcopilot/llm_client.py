import httpx

OLLAMA_BASE_URL = "http://localhost:11434"
MODEL = "qwen2.5:7b"


class LLMError(RuntimeError):
    """Ollama недоступна или вернула ошибку."""


def ask(prompt: str, model: str = MODEL, temperature: float = 0.2, post=httpx.post) -> str:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "stream": False,
    }
    try:
        response = post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            timeout=180.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise LLMError(
            "Не удалось получить ответ от Ollama. "
            "Проверьте, что она запущена (ollama serve) и модель скачана "
            f"(ollama pull {model}). Детали: {exc}"
        ) from exc
    data = response.json()
    try:
        return data["message"]["content"]
    except (KeyError, TypeError) as exc:
        raise LLMError(f"Неожиданный формат ответа Ollama: {data}") from exc
