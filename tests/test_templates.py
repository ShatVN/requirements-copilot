import pytest

from reqcopilot.templates import TemplateError, load


def test_load_returns_generate_template():
    # РўРµСЃС‚ 1: load("generate") РІРѕР·РІСЂР°С‰Р°РµС‚ СЃС‚СЂРѕРєСѓ,
    # Рё РІ РЅРµР№ РµСЃС‚СЊ РїР»РµР№СЃС…РѕР»РґРµСЂ {description}.
    result = load("generate")
    assert isinstance(result, str), f"load() РґРѕР»Р¶РµРЅ РІРµСЂРЅСѓС‚СЊ str, РїРѕР»СѓС‡РµРЅРѕ {type(result)!r}"
    assert result, "С€Р°Р±Р»РѕРЅ РЅРµ РґРѕР»Р¶РµРЅ Р±С‹С‚СЊ РїСѓСЃС‚С‹Рј"
    assert "{description}" in result, "РІ С€Р°Р±Р»РѕРЅРµ 'generate' РЅРµС‚ РїР»РµР№СЃС…РѕР»РґРµСЂР° {description}"


def test_load_missing_template_raises():
    # РўРµСЃС‚ 2: load("nonexistent") РїРѕРґРЅРёРјР°РµС‚ TemplateError.
    # РџРѕРґСЃРєР°Р·РєР°: РІ pytest РёСЃРєР»СЋС‡РµРЅРёСЏ РїСЂРѕРІРµСЂСЏСЋС‚ РєРѕРЅСЃС‚СЂСѓРєС†РёРµР№
    # with pytest.raises(TemplateError):
    #     load("nonexistent")
    with pytest.raises(TemplateError):
        load("nonexistent")


def test_load_invalid_yaml_raises(tmp_path):
    # РўРµСЃС‚ 3: YAML Р±РµР· РєР»СЋС‡Р° "template" РїРѕРґРЅРёРјР°РµС‚ TemplateError.
    path = tmp_path / "bad.yaml"
    content = "foo: bar"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(TemplateError):
        load("bad", templates_dir=tmp_path)