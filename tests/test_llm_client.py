import httpx
import pytest

from reqcopilot.llm_client import LLMError, ask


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
        json_data={"message": {"role": "assistant", "content": "С„РёРєС‚РёРІРЅС‹Р№ РѕС‚РІРµС‚"}}
    )
    result = ask("РїСЂРёРІРµС‚", post=fake_post)
    assert result == "С„РёРєС‚РёРІРЅС‹Р№ РѕС‚РІРµС‚"


def test_ask_wraps_http_error_into_llm_error():
    fake_post = make_fake_post(error=httpx.ConnectError("connection refused"))
    with pytest.raises(LLMError) as excinfo:
        ask("РїСЂРёРІРµС‚", post=fake_post)
    assert "ollama pull" in str(excinfo.value)


def test_ask_wraps_malformed_response_into_llm_error():
    fake_post = make_fake_post(json_data={"oops": "РЅРµС‚ РєР»СЋС‡Р° message"})
    with pytest.raises(LLMError):
        ask("РїСЂРёРІРµС‚", post=fake_post)
