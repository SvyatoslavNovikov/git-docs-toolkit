# Jira

Чтение задач Jira и выгрузка эпиков, стори и багов из `docs/requirements` в Jira с ключом в `external.jira`. Источник правды — репозиторий, Jira получает копию.

Требует модуль [`common`](../common/README.md).

## Что нужно

- Jira Server, Data Center или Cloud с REST API v2.
- Токен в переменной окружения `JIRA_TOKEN`: для Server/DC — Personal Access Token, для Cloud — API token и `JIRA_USER` (email) с `"auth": "basic"` в конфиге. Задавать на уровне пользователя ОС, не в файлах репозитория.
- PyYAML (`pip install pyyaml`).

## Подключение

Следуй [порядку настройки проекта](../README.md). Файлы модуля остаются в профиле.

## Что в модуле

| Файл | Что это |
|---|---|
| `scripts/jira_cli.py` | CLI: `digest`, `find`, `publish` (dry-run без `--apply`) |
| `scripts/jira.config.json` | Настройки проекта Jira, без токенов |
| `scripts/lib/jira_client.py` | Клиент REST API v2 поверх `http_client.ApiClient` |
| `scripts/lib/jira_markup.py` | Markdown → разметка Jira wiki |
| `scripts/tests/test_jira.py` | Тесты без сети: разметка, поля, dry-run, запись ключа |
| `skills/jira/SKILL.md` | Когда и как читать и выгружать |
| `config.json` | Имена защищённых переменных для клиентского пакета |

## Чего модуль не делает

Статусы, исполнители, спринты, версии, Smart Checklist и прочие поля конкретной Jira — нет: это настройки процессов, а не требования. Нужны — дописать в проекте поверх `jira_client.py`.
