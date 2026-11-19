import typer

app = typer.Typer(help="Requirements Copilot — локальный ассистент системного аналитика.")


@app.command()
def generate(
    description: str = typer.Argument(..., help="Короткое описание фичи (2-3 предложения)."),
):
    """Генерирует user stories, критерии приёмки, глоссарий и открытые вопросы."""
    typer.echo(f"[заглушка] generate: {description}")
    typer.echo("Здесь позже появится вызов локальной LLM (Ollama).")


@app.command()
def review(
    path: str = typer.Argument(..., help="Путь к .md-файлу с требованиями."),
):
    """Проверяет документ требований и выдаёт отчёт о проблемах."""
    typer.echo(f"[заглушка] review: {path}")
    typer.echo("Здесь позже появится анализ требований.")


if __name__ == "__main__":
    app()
