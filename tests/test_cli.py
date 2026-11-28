import pytest
from typer.testing import CliRunner

from reqcopilot import cli
from reqcopilot.llm_client import LLMError

runner = CliRunner()


def test_review_missing_file_exits_with_error(tmp_path):
    missing = tmp_path / "РЅРµС‚_С‚Р°РєРѕРіРѕ_С„Р°Р№Р»Р°.md"
    result = runner.invoke(cli.app, ["review", str(missing)])
    assert result.exit_code == 1
    assert "С„Р°Р№Р» РЅРµ РЅР°Р№РґРµРЅ" in result.output


def test_generate_llm_error_shows_message_and_exits(monkeypatch):
    def fake_ask(prompt):
        raise LLMError("Ollama РЅРµРґРѕСЃС‚СѓРїРЅР°")

    monkeypatch.setattr(cli, "ask", fake_ask)
    result = runner.invoke(cli.app, ["generate", "РѕРїРёСЃР°РЅРёРµ С„РёС‡Рё"])
    assert result.exit_code == 1
    assert "Ollama РЅРµРґРѕСЃС‚СѓРїРЅР°" in result.output


def test_generate_success_prints_result(monkeypatch, tmp_path):
    def fake_ask(prompt):
        assert "РѕРїРёСЃР°РЅРёРµ С„РёС‡Рё" in prompt
        return "# User Stories\nС„РёРєС‚РёРІРЅС‹Р№ РѕС‚РІРµС‚"

    monkeypatch.setattr(cli, "ask", fake_ask)
    result = runner.invoke(
        cli.app, ["generate", "РѕРїРёСЃР°РЅРёРµ С„РёС‡Рё"], env={"PYTHONIOENCODING": "utf-8"}
    )
    assert result.exit_code == 0
    assert "С„РёРєС‚РёРІРЅС‹Р№ РѕС‚РІРµС‚" in result.output
