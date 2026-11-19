import typer

from src.llm_client import LLMError, ask

app = typer.Typer(help="Requirements Copilot — локальный ассистент системного аналитика.")

GENERATE_PROMPT = """Ты помощник системного аналитика. На основе описания фичи подготовь:
1. User stories в формате "Как <роль>, я хочу <действие>, чтобы <ценность>" (2-4 штуки).
2. Критерии приёмки для каждой story в формате Given/When/Then.
3. Глоссарий: термины предметной области, встречающиеся в описании.
4. Открытые вопросы к заказчику.

Отвечай по-русски, в markdown. Не придумывай факты, которых нет в описании —
если чего-то не хватает, вынеси это в открытые вопросы.

Описание фичи:
{description}
"""


@app.command()
def generate(
    description: str = typer.Argument(..., help="Короткое описание фичи (2-3 предложения)."),
):
    """Генерирует user stories, критерии приёмки, глоссарий и открытые вопросы."""
    try:
        result = ask(GENERATE_PROMPT.format(description=description))
    except LLMError as exc:
        typer.echo(f"Ошибка: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(result)


@app.command()
def review(
    path: str = typer.Argument(..., help="Путь к .md-файлу с требованиями."),
):
    """Проверяет документ требований и выдаёт отчёт о проблемах."""
    typer.echo(f"[заглушка] review: {path}")
    typer.echo("Здесь позже появится анализ требований.")


if __name__ == "__main__":
    app()
