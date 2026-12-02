import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors
from google.genai import types


DATABASE_PATH = Path(__file__).with_name("sales.db")
MODEL = "gemini-2.5-flash"

SCHEMA = """
customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT)
orders (id INTEGER PRIMARY KEY, customer_id INTEGER, product TEXT,
        amount REAL, order_date TEXT)
Relationship: orders.customer_id references customers.id
"""

GREEN = "\033[92m"
RED = "\033[91m"
RESET = "\033[0m"


def generate_sql(question: str) -> str:
    load_dotenv(Path(__file__).with_name(".env"), override=True)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key.lower() == "your_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing or still a placeholder. Create a key at "
            "https://aistudio.google.com/apikey, then replace the placeholder "
            "in .env with GEMINI_API_KEY=your_actual_key. Keep the key private."
        )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL,
        contents=(
            "Generate one SQLite SELECT query using only the schema below. "
            "Return ONLY SQL, with no markdown or explanation. "
            "Do not generate INSERT, UPDATE, DELETE, or other write statements. "
            "Always include LIMIT 50.\n\n"
            f"Schema:\n{SCHEMA}\nQuestion: {question}"
        ),
        config=types.GenerateContentConfig(temperature=0),
    )
    content = response.text
    if not content:
        raise RuntimeError("Gemini returned an empty SQL response.")
    return content.strip().strip("`")


def run_query(sql: str) -> list[dict[str, object]]:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            "sales.db not found. Run create_db.py first."
        )
    if not sql.lstrip().upper().startswith(("SELECT", "WITH")):
        raise ValueError("Only SELECT queries are allowed.")

    connection = sqlite3.connect(
        f"file:{DATABASE_PATH.as_posix()}?mode=ro",
        uri=True,
    )
    try:
        connection.execute("PRAGMA query_only = ON")
        connection.row_factory = sqlite3.Row
        cursor = connection.execute(sql)
        if cursor.description is None:
            raise ValueError("The generated SQL did not return rows.")

        return [dict(row) for row in cursor.fetchall()]
    finally:
        connection.close()


def print_table(rows: list[dict[str, object]]) -> None:
    if not rows:
        print(f"{GREEN}Query completed; no rows returned.{RESET}")
        return

    headers = list(rows[0])
    values = [
        [
            "NULL" if row.get(header) is None else str(row.get(header))
            for header in headers
        ]
        for row in rows
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in values))
        for index, header in enumerate(headers)
    ]

    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in values:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))
    print(f"{GREEN}{len(rows)} row(s) returned.{RESET}")


def run_console() -> None:
    print(f"{GREEN}Welcome to the Text-to-SQL console.{RESET}")
    print("Commands: schema (show tables), quit/exit (stop)")
    print(f"\nDatabase schema:\n{SCHEMA.strip()}\n")

    while True:
        try:
            question = input("Enter your question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{GREEN}Goodbye.{RESET}")
            break

        command = question.casefold()
        if command in {"quit", "exit"}:
            print(f"{GREEN}Goodbye.{RESET}")
            break
        if command == "schema":
            print(f"\nDatabase schema:\n{SCHEMA.strip()}\n")
            continue
        if not question:
            print(f"{RED}Please enter a question or command.{RESET}")
            continue

        try:
            sql = generate_sql(question)
            print(f"\nGenerated SQL:\n{sql}\n")
            print_table(run_query(sql))
        except (
            errors.APIError,
            FileNotFoundError,
            RuntimeError,
            sqlite3.Error,
            ValueError,
        ) as error:
            print(f"{RED}Error: {error}{RESET}")


if __name__ == "__main__":
    run_console()
