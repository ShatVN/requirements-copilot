from pathlib import Path

import yaml

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


class TemplateError(RuntimeError):
    """Шаблон не найден или имеет неверную структуру."""


def load(name: str) -> str:
    path = TEMPLATES_DIR / f"{name}.yaml"
    if not path.exists():
        raise TemplateError(f"Шаблон не найден: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "template" not in data:
        raise TemplateError(
            f"В {path.name} должен быть ключ 'template' с текстом промпта"
        )
    return data["template"]
