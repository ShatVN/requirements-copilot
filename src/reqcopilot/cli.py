from pathlib import Path

import typer

from reqcopilot.llm_client import LLMError, ask
from reqcopilot.templates import TemplateError, load as load_template

app = typer.Typer(help="Requirements Copilot вЂ” Р»РѕРєР°Р»СЊРЅС‹Р№ Р°СЃСЃРёСЃС‚РµРЅС‚ СЃРёСЃС‚РµРјРЅРѕРіРѕ Р°РЅР°Р»РёС‚РёРєР°.")


@app.command()
def generate(
    description: str = typer.Argument(..., help="РљРѕСЂРѕС‚РєРѕРµ РѕРїРёСЃР°РЅРёРµ С„РёС‡Рё (2-3 РїСЂРµРґР»РѕР¶РµРЅРёСЏ)."),
):
    """Р“РµРЅРµСЂРёСЂСѓРµС‚ user stories, РєСЂРёС‚РµСЂРёРё РїСЂРёС‘РјРєРё, РіР»РѕСЃСЃР°СЂРёР№ Рё РѕС‚РєСЂС‹С‚С‹Рµ РІРѕРїСЂРѕСЃС‹."""
    try:
        prompt = load_template("generate").format(description=description)
        result = ask(prompt)
    except TemplateError as exc:
        typer.echo(f"РћС€РёР±РєР°: {exc}", err=True)
        raise typer.Exit(code=1)
    except LLMError as exc:
        typer.echo(f"РћС€РёР±РєР°: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(result)


@app.command()
def review(
    path: str = typer.Argument(..., help="РџСѓС‚СЊ Рє .md-С„Р°Р№Р»Сѓ СЃ С‚СЂРµР±РѕРІР°РЅРёСЏРјРё."),
):
    """РџСЂРѕРІРµСЂСЏРµС‚ РґРѕРєСѓРјРµРЅС‚ С‚СЂРµР±РѕРІР°РЅРёР№ Рё РІС‹РґР°С‘С‚ РѕС‚С‡С‘С‚ Рѕ РїСЂРѕР±Р»РµРјР°С…."""
    file = Path(path)
    if not file.is_file():
        typer.echo(f"РћС€РёР±РєР°: С„Р°Р№Р» РЅРµ РЅР°Р№РґРµРЅ: {path}", err=True)
        raise typer.Exit(code=1)
    document = file.read_text(encoding="utf-8")
    try:
        prompt = load_template("review").format(document=document)
        result = ask(prompt)
    except TemplateError as exc:
        typer.echo(f"РћС€РёР±РєР°: {exc}", err=True)
        raise typer.Exit(code=1)
    except LLMError as exc:
        typer.echo(f"РћС€РёР±РєР°: {exc}", err=True)
        raise typer.Exit(code=1)
    typer.echo(result)


if __name__ == "__main__":
    app()
