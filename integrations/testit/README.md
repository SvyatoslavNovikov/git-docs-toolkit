# Test IT

Выгрузка кейсов `docs/tests/cases` в Test IT (work items, globalId в `external.testit`) и результатов прогонов `docs/tests/runs` (автотесты с `externalId` = ID кейса, тест-ран по конфигурации). Источник правды — репозиторий.

Требует модуль [`common`](../common/README.md).

## Что нужно

- Test IT с REST API v2.
- Токен в переменной окружения `TMS_PRIVATE_TOKEN` (заголовок `PrivateToken`). Задавать на уровне пользователя ОС, не в файлах репозитория.
- PyYAML (`pip install pyyaml`).

## Подключение

Следуй [порядку настройки проекта](../README.md). Файлы модуля остаются в профиле.

## Что в модуле

| Файл | Что это |
|---|---|
| `scripts/testit_cli.py` | CLI: `push-cases`, `push-results` (dry-run без `--apply`) |
| `scripts/testit.config.json` | Проект, секция, конфигурация, без токенов |
| `scripts/lib/testit_client.py` | Клиент REST API v2 поверх `http_client.ApiClient` |
| `scripts/tests/test_testit.py` | Тесты без сети: work item, dry-run, globalId, результаты |
| `skills/testit/SKILL.md` | Когда и как выгружать |
| `config.json` | Имена защищённых переменных для клиентского пакета |

## Что не проверено и чего модуль не делает

- Формат результатов (`outcome` вместе с `statusCode`) взят из работающей интеграции проекта ELKA; на другой версии Test IT сверить с документацией API.
- Если автотест с таким `externalId` уже есть (HTTP 409), CLI его не пересоздаёт и связь с work item заново не ставит.
- Тест-планы, чек-листы, вложения, синхронизация из Test IT обратно в репозиторий — нет.
