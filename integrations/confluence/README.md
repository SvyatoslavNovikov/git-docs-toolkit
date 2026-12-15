# Confluence

Чтение страниц Confluence как текста (источник для требований) и публикация артефактов `docs/` и конспектов встреч с ID страницы в `external.confluence`.

Требует модуль [`common`](../common/README.md).

## Что нужно

- Confluence Server, Data Center или Cloud с REST API `/rest/api/content`.
- Токен в переменной окружения `CONF_TOKEN`: для Server/DC — Personal Access Token, для Cloud — API token и `CONF_USER` (email) с `"auth": "basic"` в конфиге. Задавать на уровне пользователя ОС, не в файлах репозитория.
- PyYAML (`pip install pyyaml`).

## Подключение

Следуй [порядку настройки проекта](../README.md). Файлы модуля остаются в профиле.

## Что в модуле

| Файл | Что это |
|---|---|
| `scripts/confluence_cli.py` | CLI: `read`, `search`, `publish` (dry-run без `--apply`) |
| `scripts/confluence.config.json` | Пространство и родитель по умолчанию, без токенов |
| `scripts/lib/confluence_client.py` | Клиент REST API поверх `http_client.ApiClient` |
| `scripts/lib/confluence_markup.py` | Markdown → storage-формат и storage → текст |
| `scripts/tests/test_confluence.py` | Тесты без сети: разметка, ID страницы, dry-run, запись ID |
| `skills/confluence/SKILL.md` | Когда и как читать и публиковать |
| `config.json` | Имена защищённых переменных для клиентского пакета |

## Чего модуль не делает

Вложения, макросы кроме блока кода, упоминания людей, страницы демо по шаблону конкретной команды — нет. Нужны — дописать в проекте поверх `confluence_client.py` и `confluence_markup.py`.
