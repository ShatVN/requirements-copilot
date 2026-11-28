from pathlib import Path

import typer

from src.llm_client import LLMError, ask
from src.templates import TemplateError, load as load_template

app = typer.Typer(help="Requirements Copilot — локальный ассистент системного аналитика.")


@app.command()
def generate(
    description: str = typer.Argument(..., help="Короткое описание фичи (2-3 предложения)."),
):
    """Генерирует user stories, критерии приёмки, глоссарий и открытые вопросы."""
    try:
        prompt = load_template("generate").format(description=description)
        result = ask(prompt)
    except TemplateError as exc:
        typer.echo(f"Ошибка: {exc}", err=True)
        raise typer.Exit(code=1)
    except LLMError as exc:
        typer.echo(f"Ошибка: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(result)


@app.command()
def review(
    path: str = typer.Argument(..., help="Путь к .md-файлу с требованиями."),
):
    """Проверяет документ требований и выдаёт отчёт о проблемах."""
    file = Path(path)
    if not file.is_file():
        typer.echo(f"Ошибка: файл не найден: {path}", err=True)
        raise typer.Exit(code=1)
    document = file.read_text(encoding="utf-8")
    try:
        prompt = load_template("review").format(document=document)
        result = ask(prompt)
    except TemplateError as exc:
        typer.echo(f"Ошибка: {exc}", err=True)
        raise typer.Exit(code=1)
    except LLMError as exc:
        typer.echo(f"Ошибка: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(result)


if __name__ == "__main__":
    app()
