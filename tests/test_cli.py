import pytest
from typer.testing import CliRunner

from src import cli
from src.llm_client import LLMError

runner = CliRunner()


def test_review_missing_file_exits_with_error(tmp_path):
    missing = tmp_path / "нет_такого_файла.md"
    result = runner.invoke(cli.app, ["review", str(missing)])
    assert result.exit_code == 1
    assert "файл не найден" in result.output


def test_generate_llm_error_shows_message_and_exits(monkeypatch):
    def fake_ask(prompt):
        raise LLMError("Ollama недоступна")

    monkeypatch.setattr(cli, "ask", fake_ask)
    result = runner.invoke(cli.app, ["generate", "описание фичи"])
    assert result.exit_code == 1
    assert "Ollama недоступна" in result.output


def test_generate_success_prints_result(monkeypatch, tmp_path):
    def fake_ask(prompt):
        assert "описание фичи" in prompt
        return "# User Stories\nфиктивный ответ"

    monkeypatch.setattr(cli, "ask", fake_ask)
    result = runner.invoke(
        cli.app, ["generate", "описание фичи"], env={"PYTHONIOENCODING": "utf-8"}
    )
    assert result.exit_code == 0
    assert "фиктивный ответ" in result.output
