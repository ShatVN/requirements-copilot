import httpx
import pytest

from src.llm_client import LLMError, ask


def make_fake_post(status_code=200, json_data=None, error=None):
    def fake_post(url, json=None, timeout=None):
        if error is not None:
            raise error
        request = httpx.Request("POST", url)
        return httpx.Response(
            status_code,
            json=json_data,
            request=request,
        )

    return fake_post


def test_ask_returns_content_from_response():
    fake_post = make_fake_post(
        json_data={"message": {"role": "assistant", "content": "фиктивный ответ"}}
    )
    result = ask("привет", post=fake_post)
    assert result == "фиктивный ответ"


def test_ask_wraps_http_error_into_llm_error():
    fake_post = make_fake_post(error=httpx.ConnectError("connection refused"))
    with pytest.raises(LLMError) as excinfo:
        ask("привет", post=fake_post)
    assert "ollama pull" in str(excinfo.value)


def test_ask_wraps_malformed_response_into_llm_error():
    fake_post = make_fake_post(json_data={"oops": "нет ключа message"})
    with pytest.raises(LLMError):
        ask("привет", post=fake_post)
