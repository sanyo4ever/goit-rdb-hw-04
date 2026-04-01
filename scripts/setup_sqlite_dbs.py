from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DB_DIR = ROOT / "db"
DATA_DIR = ROOT / "data" / "topic3"
SQL_DIR = ROOT / "sql" / "runtime"


def run_script(connection: sqlite3.Connection, path: Path) -> None:
    connection.executescript(path.read_text(encoding="utf-8"))


def import_csv(connection: sqlite3.Connection, table_name: str, csv_path: Path) -> None:
    with csv_path.open("r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        field_names = reader.fieldnames or []
        placeholders = ", ".join("?" for _ in field_names)
        columns = ", ".join(field_names)
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        rows = [tuple(row[column] for column in field_names) for row in reader]
        connection.executemany(sql, rows)


def create_library_management_db() -> Path:
    DB_DIR.mkdir(exist_ok=True)
    db_path = DB_DIR / "library_management.db"
    if db_path.exists():
        db_path.unlink()

    connection = sqlite3.connect(db_path)
    try:
        run_script(connection, SQL_DIR / "01_library_management_schema_sqlite.sql")
        run_script(connection, SQL_DIR / "02_library_management_seed_sqlite.sql")
        connection.commit()
    finally:
        connection.close()

    return db_path


def create_topic3_db() -> Path:
    DB_DIR.mkdir(exist_ok=True)
    db_path = DB_DIR / "topic3_hw04.db"
    if db_path.exists():
        db_path.unlink()

    connection = sqlite3.connect(db_path)
    try:
        run_script(connection, SQL_DIR / "03_topic3_schema_sqlite.sql")

        import_order = [
            "categories",
            "customers",
            "employees",
            "suppliers",
            "shippers",
            "products",
            "orders",
            "order_details",
        ]

        for table_name in import_order:
            import_csv(connection, table_name, DATA_DIR / f"{table_name}.csv")

        connection.commit()
    finally:
        connection.close()

    return db_path


def count_rows(db_path: Path, table_name: str) -> int:
    connection = sqlite3.connect(db_path)
    try:
        return connection.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    finally:
        connection.close()


def main() -> None:
    library_db = create_library_management_db()
    topic3_db = create_topic3_db()

    print(f"Created {library_db}")
    print(f"authors: {count_rows(library_db, 'authors')}")
    print(f"genres: {count_rows(library_db, 'genres')}")
    print(f"books: {count_rows(library_db, 'books')}")
    print(f"users: {count_rows(library_db, 'users')}")
    print(f"borrowed_books: {count_rows(library_db, 'borrowed_books')}")
    print()
    print(f"Created {topic3_db}")
    print(f"categories: {count_rows(topic3_db, 'categories')}")
    print(f"customers: {count_rows(topic3_db, 'customers')}")
    print(f"employees: {count_rows(topic3_db, 'employees')}")
    print(f"order_details: {count_rows(topic3_db, 'order_details')}")
    print(f"orders: {count_rows(topic3_db, 'orders')}")
    print(f"products: {count_rows(topic3_db, 'products')}")
    print(f"shippers: {count_rows(topic3_db, 'shippers')}")
    print(f"suppliers: {count_rows(topic3_db, 'suppliers')}")


if __name__ == "__main__":
    main()
