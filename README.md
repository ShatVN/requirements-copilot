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
- GUI на tkinter — генерация и проверка по файлу .docx или .txt, без консоли.
- Промпты хранятся в YAML-шаблонах (`templates/`) — правка без изменения кода.

Полное руководство пользователя: [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

Пример реального вывода `generate`: [examples/generated_password_reset.md](examples/generated_password_reset.md).

**Версия:** 1.0.0 · **Лицензия:** [MIT](LICENSE)

## Требования

- Python 3.11+ (не нужен для собранного exe и установщика)
- [Ollama](https://ollama.com) с моделью `qwen2.5:7b`

## Установка

Способ 1 — установщик для обычных пользователей (Python не нужен): скачайте
`Requirements-analyzer-setup-1.0.0.exe` со страницы
[Releases](https://github.com/ShatVN/requirements-copilot/releases) и запустите.
Установщик ставит приложение в папку пользователя, создаёт ярлыки, а по
желанию (отдельные чекбоксы) скачивает и ставит Ollama с моделью
`qwen2.5:7b` — для этих двух галочек нужен интернет. Подробности и
предупреждение про SmartScreen: [docs/USER_GUIDE.md](docs/USER_GUIDE.md),
раздел 2.1.

Способ 2 — из исходников (для разработки):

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

Первый запуск CLI не обязателен — есть графический интерфейс:

```powershell
.\.venv\Scripts\requirements-copilot-gui.exe
```

Окно с двумя разделами: «Проверка корректности требований» (отчёт ревью по
выбранному файлу) и «Генерация постановки» (черновик требований из документа).
Обе кнопки открывают выбор файла .docx или .txt, результат появляется в поле
внизу, «Сохранить результат» пишет его в файл (utf-8). Во время запроса кнопки
блокируются, окно можно свернуть. Нужна запущенная Ollama — та же, что и для CLI.

## Сборка exe

Из исходников собирается однофайловый exe с GUI и шаблонами внутри — можно
запускать на машине без Python (Ollama по-прежнему нужна отдельно):

```powershell
.\.venv\Scripts\pyinstaller.exe requirements-copilot.spec --noconfirm
& "dist\Requirements analyzer.exe"
```

Первый запуск exe занимает заметно дольше обычного: однофайловая сборка
распаковывается во временную папку.

Сборка установщика Windows (нужен [Inno Setup 6](https://jrsoftware.org/isinfo.php)
с ISCC.exe в `C:\Program Files (x86)\Inno Setup 6`):

```powershell
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" installer\requirements-analyzer.iss
```

Готовый установщик: `dist\Requirements-analyzer-setup-1.0.0.exe`. Перед сборкой
установщика exe должен быть собран (он упаковывается внутрь).

## Тесты

Тесты не требуют запущенной Ollama (HTTP-вызовы подменяются):

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Структура проекта

```
src/reqcopilot/     исходный код пакета (src-layout): CLI, GUI, чтение .docx/.txt
templates/          YAML-шаблоны промптов
tests/              pytest-тесты (CLI, LLM-клиент, шаблоны, документы, GUI)
examples/           пример входного документа и пример вывода generate
```

## Статус

MVP. Дальше: сохранение отчётов в файл, конфиг модели через YAML, CI.
