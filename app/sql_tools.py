
import sqlite3
from pathlib import Path
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "enterprise.db"
EXCEL_PATH = BASE_DIR / "documents" / "employee_data.xlsx"


def initialize_database():
    DB_PATH.parent.mkdir(exist_ok=True)

    workbook = load_workbook(EXCEL_PATH, data_only=True)

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS leave_balances (
                employee_id INTEGER PRIMARY KEY,
                name TEXT,
                leave_balance INTEGER
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                department TEXT PRIMARY KEY,
                employee_count INTEGER
            )
        """)

        cursor.execute("DELETE FROM leave_balances")
        cursor.execute("DELETE FROM departments")

        for row in workbook["Leave"].iter_rows(
            min_row=2, values_only=True
        ):
            if row[0] is not None:
                cursor.execute(
                    "INSERT INTO leave_balances VALUES (?, ?, ?)",
                    (row[0], row[1], row[2])
                )

        for row in workbook["Departments"].iter_rows(
            min_row=2, values_only=True
        ):
            if row[0] is not None:
                cursor.execute(
                    "INSERT INTO departments VALUES (?, ?)",
                    (row[0], row[1])
                )

    workbook.close()


def get_leave_balance(emp_id):
    with sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    ) as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT leave_balance FROM leave_balances WHERE employee_id = ?",
            (emp_id,)
        )

        result = cursor.fetchone()

    return result[0] if result else None


def count_employees(department):
    with sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    ) as connection:
        cursor = connection.cursor()

        cursor.execute(
            "SELECT employee_count FROM departments WHERE department = ?",
            (department,)
        )

        result = cursor.fetchone()

    return result[0] if result else None


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully!")
