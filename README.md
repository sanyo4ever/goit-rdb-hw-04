# goit-rdb-hw-04

Домашнє завдання до теми 4: DML, DDL та складні SQL-вирази.

У репозиторії:

- [SQL для створення схеми `LibraryManagement`](sql/01_library_management_schema.sql)
- [SQL для тестових даних `LibraryManagement`](sql/02_library_management_seed.sql)
- [SQL для об'єднання таблиць з CSV-датасету](sql/03_topic3_inner_join.sql)
- [SQL для запитів пункту 4](sql/04_analytics_queries.sql)
- [Відповіді на питання з пункту 4](answers/task4_answers.md)
- [CSV-датасет для пунктів 3-4](data/README.md)
- [Скріншоти](screenshots/README.md)

Локально для автоматичної перевірки створюються дві нові бази даних:

1. `LibraryManagement` з нуля за структурою із завдання.
2. `topic3_hw04` з нуля на основі CSV-файлів у цьому репозиторії.

Щоб перевідтворити локальні артефакти:

1. `python3 scripts/setup_sqlite_dbs.py`
2. `python3 scripts/generate_report.py`
3. `npm install`
4. `npx playwright install chromium`
5. `npm run screenshots`

Після цього будуть створені:

- локальні SQLite-бази в папці `db/`
- HTML-звіт у `report/index.html`
- скріншоти у `screenshots/`
