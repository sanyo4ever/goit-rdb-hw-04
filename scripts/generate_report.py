from __future__ import annotations

import html
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DB_DIR = ROOT / "db"
REPORT_PATH = ROOT / "report" / "index.html"
SQL_DIR = ROOT / "sql"


def load_sql(path: str) -> str:
    return (SQL_DIR / path).read_text(encoding="utf-8").strip()


def connect(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def query(connection: sqlite3.Connection, sql: str) -> list[sqlite3.Row]:
    return list(connection.execute(sql))


def render_code_block(sql: str) -> str:
    return f"<pre><code>{html.escape(sql)}</code></pre>"


def render_table(rows: list[sqlite3.Row]) -> str:
    if not rows:
        return "<p>No rows returned.</p>"

    headers = rows[0].keys()
    thead = "".join(f"<th>{html.escape(str(header))}</th>" for header in headers)
    body_rows = []

    for row in rows:
        cells = "".join(
            f"<td>{html.escape('' if value is None else str(value))}</td>"
            for value in row
        )
        body_rows.append(f"<tr>{cells}</tr>")

    tbody = "".join(body_rows)
    return f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>"


def render_schema_summary(connection: sqlite3.Connection, table_names: list[str]) -> str:
    chunks: list[str] = []
    for table_name in table_names:
        rows = query(connection, f"PRAGMA table_info({table_name})")
        chunks.append(f"<h3>{html.escape(table_name)}</h3>")
        chunks.append(render_table(rows))
    return "".join(chunks)


def main() -> None:
    library_connection = connect(DB_DIR / "library_management.db")
    topic3_connection = connect(DB_DIR / "topic3_hw04.db")

    try:
        schema_sql = load_sql("01_library_management_schema.sql")
        seed_sql = load_sql("02_library_management_seed.sql")
        join_sql = load_sql("03_topic3_inner_join.sql")
        library_tables = ["authors", "genres", "books", "users", "borrowed_books"]
        library_sample_sql = """
        SELECT
            bb.borrow_id,
            b.title,
            a.author_name,
            g.genre_name,
            u.username,
            bb.borrow_date,
            bb.return_date
        FROM borrowed_books AS bb
        INNER JOIN books AS b ON bb.book_id = b.book_id
        INNER JOIN authors AS a ON b.author_id = a.author_id
        INNER JOIN genres AS g ON b.genre_id = g.genre_id
        INNER JOIN users AS u ON bb.user_id = u.user_id
        ORDER BY bb.borrow_id;
        """

        join_count_sql = """
        SELECT COUNT(*) AS inner_join_count
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id;
        """

        join_preview_sql = """
        SELECT
            od.id AS order_detail_id,
            o.id AS order_id,
            o.date AS order_date,
            c.name AS customer_name,
            p.name AS product_name,
            cat.name AS category_name,
            e.employee_id,
            sh.name AS shipper_name,
            s.name AS supplier_name,
            od.quantity,
            p.price
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id
        LIMIT 10;
        """

        left_count_sql = """
        SELECT COUNT(*) AS left_join_count
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        LEFT JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id;
        """

        right_count_sql = """
        SELECT COUNT(*) AS right_join_count
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id
        RIGHT JOIN customers AS c ON o.customer_id = c.id;
        """

        filtered_sql = """
        SELECT
            od.id AS order_detail_id,
            o.id AS order_id,
            cat.name AS category_name,
            e.employee_id,
            od.quantity,
            p.name AS product_name
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id
        WHERE e.employee_id > 3 AND e.employee_id <= 10
        LIMIT 10;
        """

        filtered_count_sql = """
        SELECT COUNT(*) AS filtered_join_count
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id
        WHERE e.employee_id > 3 AND e.employee_id <= 10;
        """

        grouped_sql = """
        SELECT
            cat.name AS category_name,
            COUNT(*) AS row_count,
            AVG(od.quantity) AS average_quantity
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id
        WHERE e.employee_id > 3 AND e.employee_id <= 10
        GROUP BY cat.name
        ORDER BY cat.name;
        """

        final_sql = """
        SELECT
            cat.name AS category_name,
            COUNT(*) AS row_count,
            AVG(od.quantity) AS average_quantity
        FROM order_details AS od
        INNER JOIN orders AS o ON od.order_id = o.id
        INNER JOIN customers AS c ON o.customer_id = c.id
        INNER JOIN products AS p ON od.product_id = p.id
        INNER JOIN categories AS cat ON p.category_id = cat.id
        INNER JOIN employees AS e ON o.employee_id = e.employee_id
        INNER JOIN shippers AS sh ON o.shipper_id = sh.id
        INNER JOIN suppliers AS s ON p.supplier_id = s.id
        WHERE e.employee_id > 3 AND e.employee_id <= 10
        GROUP BY cat.name
        HAVING AVG(od.quantity) > 21
        ORDER BY row_count DESC
        LIMIT 4 OFFSET 1;
        """

        REPORT_PATH.parent.mkdir(exist_ok=True)
        REPORT_PATH.write_text(
            f"""<!DOCTYPE html>
<html lang="uk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>goit-rdb-hw-04 report</title>
  <style>
    :root {{
      --bg: #f6f4ee;
      --panel: #fffdf8;
      --text: #1f2430;
      --muted: #5a6272;
      --line: #d8d1c2;
      --accent: #a63d40;
      --accent-soft: #f3d9cf;
      --mono: "SFMono-Regular", "Menlo", "Consolas", monospace;
      --sans: "Avenir Next", "Segoe UI", sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background:
        radial-gradient(circle at top left, #fff3da 0, transparent 30%),
        linear-gradient(180deg, #f8f3e8 0%, var(--bg) 100%);
      color: var(--text);
      font-family: var(--sans);
    }}
    main {{
      width: min(1320px, calc(100vw - 48px));
      margin: 0 auto;
      padding: 32px 0 56px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 42px;
    }}
    p.lead {{
      margin: 0 0 24px;
      color: var(--muted);
      font-size: 18px;
    }}
    section {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 24px;
      padding: 28px;
      margin-bottom: 24px;
      box-shadow: 0 12px 36px rgba(41, 46, 60, 0.08);
    }}
    h2 {{
      margin-top: 0;
      font-size: 28px;
      color: var(--accent);
    }}
    h3 {{
      margin-bottom: 10px;
      font-size: 20px;
    }}
    .meta {{
      display: inline-block;
      padding: 6px 12px;
      border-radius: 999px;
      background: var(--accent-soft);
      color: #6a2729;
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 14px;
    }}
    pre {{
      overflow-x: auto;
      padding: 16px;
      background: #231f20;
      color: #f8f2e8;
      border-radius: 16px;
      font-family: var(--mono);
      font-size: 14px;
      line-height: 1.5;
      white-space: pre-wrap;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
      background: white;
      border-radius: 12px;
      overflow: hidden;
    }}
    th, td {{
      border: 1px solid #e6e0d3;
      padding: 10px 12px;
      text-align: left;
      vertical-align: top;
    }}
    th {{
      background: #f4efe4;
    }}
    .grid {{
      display: grid;
      gap: 20px;
      grid-template-columns: 1fr;
    }}
    .note {{
      margin: 12px 0 0;
      padding: 14px 16px;
      border-left: 4px solid var(--accent);
      background: #fff7ec;
      color: #5c4a2e;
    }}
  </style>
</head>
<body>
  <main>
    <h1>goit-rdb-hw-04</h1>
    <p class="lead">Автоматично згенерований звіт по DDL, DML та складних SQL-запитах.</p>

    <section id="p1_schema">
      <div class="meta">Пункт 1</div>
      <h2>Схема LibraryManagement</h2>
      <h3>MySQL DDL</h3>
      {render_code_block(schema_sql)}
      <h3>Створені таблиці у новій локальній БД</h3>
      {render_schema_summary(library_connection, library_tables)}
    </section>

    <section id="p2_seed">
      <div class="meta">Пункт 2</div>
      <h2>Тестові дані</h2>
      <h3>MySQL DML</h3>
      {render_code_block(seed_sql)}
      <h3>Результат вставки тестових записів</h3>
      {render_table(query(library_connection, library_sample_sql))}
    </section>

    <section id="p3_join">
      <div class="meta">Пункт 3</div>
      <h2>INNER JOIN для всіх таблиць з CSV</h2>
      {render_code_block(join_sql)}
      <h3>Кількість рядків</h3>
      {render_table(query(topic3_connection, join_count_sql))}
      <h3>Перші 10 рядків результату</h3>
      {render_table(query(topic3_connection, join_preview_sql))}
    </section>

    <section id="p4_1_count">
      <div class="meta">Пункт 4.1</div>
      <h2>COUNT для базового INNER JOIN</h2>
      {render_code_block(join_count_sql.strip())}
      {render_table(query(topic3_connection, join_count_sql))}
    </section>

    <section id="p4_2_outer_joins">
      <div class="meta">Пункт 4.2</div>
      <h2>Порівняння INNER, LEFT та RIGHT JOIN</h2>
      <h3>LEFT JOIN для customers</h3>
      {render_code_block(left_count_sql.strip())}
      {render_table(query(topic3_connection, left_count_sql))}
      <h3>RIGHT JOIN для customers</h3>
      {render_code_block(right_count_sql.strip())}
      {render_table(query(topic3_connection, right_count_sql))}
      <p class="note">LEFT JOIN не змінює кількість рядків, бо для кожного замовлення покупець існує. RIGHT JOIN додає покупців без замовлень, тому рядків стає більше.</p>
    </section>

    <section id="p4_3_filtered">
      <div class="meta">Пункт 4.3</div>
      <h2>Фільтрація за employee_id</h2>
      {render_code_block(filtered_sql.strip())}
      <h3>Кількість рядків після фільтрації</h3>
      {render_table(query(topic3_connection, filtered_count_sql))}
      <h3>Перші 10 рядків</h3>
      {render_table(query(topic3_connection, filtered_sql))}
    </section>

    <section id="p4_4_grouped">
      <div class="meta">Пункт 4.4</div>
      <h2>Групування за категорією</h2>
      {render_code_block(grouped_sql.strip())}
      {render_table(query(topic3_connection, grouped_sql))}
    </section>

    <section id="p4_5_7_final">
      <div class="meta">Пункти 4.5-4.7</div>
      <h2>HAVING, ORDER BY, LIMIT, OFFSET</h2>
      {render_code_block(final_sql.strip())}
      {render_table(query(topic3_connection, final_sql))}
    </section>
  </main>
</body>
</html>
""",
            encoding="utf-8",
        )
    finally:
        library_connection.close()
        topic3_connection.close()


if __name__ == "__main__":
    main()
