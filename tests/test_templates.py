import pytest

from src.templates import TemplateError, load


def test_load_returns_generate_template():
    # Тест 1: load("generate") возвращает строку,
    # и в ней есть плейсхолдер {description}.
    result = load("generate")
    assert isinstance(result, str), f"load() должен вернуть str, получено {type(result)!r}"
    assert result, "шаблон не должен быть пустым"
    assert "{description}" in result, "в шаблоне 'generate' нет плейсхолдера {description}"


def test_load_missing_template_raises():
    # Тест 2: load("nonexistent") поднимает TemplateError.
    # Подсказка: в pytest исключения проверяют конструкцией
    # with pytest.raises(TemplateError):
    #     load("nonexistent")
    with pytest.raises(TemplateError):
        load("nonexistent")


def test_load_invalid_yaml_raises(tmp_path):
    # Тест 3: YAML без ключа "template" поднимает TemplateError.
    path = tmp_path / "bad.yaml"
    content = "foo: bar"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(TemplateError):
        load("bad", templates_dir=tmp_path)