# Requirements Copilot

Локальный ассистент системного аналитика: превращает короткое описание фичи в
user stories с критериями приёмки и находит проблемы в готовых документах
требований. Работает полностью офлайн — LLM запускается локально через
[Ollama](https://ollama.com), данные никуда не отправляются.

## Возможности

- `generate` — по описанию фичи (2–3 предложения) генерирует:
  user stories, критерии приёмки Given/When/Then, глоссарий, открытые вопросы.
- `review` — проверяет .md-документ требований и выдаёт отчёт:
  двусмысленности, неконкретные (не-SMART) требования, отсутствующие критерии
  приёмки, что уточнить у заказчика.
- Промпты хранятся в YAML-шаблонах (`templates/`) — правка без изменения кода.

Полное руководство пользователя: [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

Пример реального вывода `generate`: [examples/generated_password_reset.md](examples/generated_password_reset.md).

Пример реального вывода `generate`: [examples/generated_password_reset.md](examples/generated_password_reset.md).

## Требования

- Python 3.11+
- [Ollama](https://ollama.com) с моделью `qwen2.5:7b`

## Установка

```powershell
git clone <url-репозитория>
cd requirements-copilot
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Запуск

```powershell
# модель должна быть скачана: ollama pull qwen2.5:7b
.\.venv\Scripts\requirements-copilot.exe generate "Пользователь восстанавливает пароль по email. Ссылка действует 30 минут."
.\.venv\Scripts\requirements-copilot.exe review examples\requirements_sample.md
```

Первая генерация на CPU занимает 1–3 минуты.

## Тесты

Тесты не требуют запущенной Ollama (HTTP-вызовы подменяются):

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Структура проекта

```
src/reqcopilot/     исходный код пакета (src-layout)
templates/          YAML-шаблоны промптов
tests/              pytest-тесты (CLI, LLM-клиент, загрузчик шаблонов)
examples/           пример входного документа и пример вывода generate
```

## Статус

MVP. Дальше: сохранение отчётов в файл, конфиг модели через YAML, CI.
