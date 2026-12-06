import sqlite3
import re
import requests

import os
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "<your-openrouter-api-key>")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "nvidia/nemotron-3.5-lightning:free"
DB_PATH = "sample_store.db"
MAX_ROWS = 50
MAX_RETRIES = 3

BLOCKED_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|REPLACE|ATTACH|DETACH)\b",
    re.IGNORECASE,
)


def get_readonly_conn() -> sqlite3.Connection:
    """Opens a true read-only connection via URI."""
    conn = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def get_schema() -> str:
    """Returns CREATE TABLE statements for all user tables."""
    conn = get_readonly_conn()
    cur = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    )
    schema = "\n\n".join(row[0] for row in cur.fetchall())
    conn.close()
    return schema


def ask_llm(messages: list) -> str:
    """Calls OpenRouter and returns the assistant message content."""
    resp = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={"model": MODEL, "messages": messages},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def extract_sql(text: str) -> str | None:
    """Pulls the first SQL block from LLM response."""
    match = re.search(r"```sql\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    # fallback: look for SELECT anywhere
    match = re.search(r"(SELECT\s.+?;)", text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None


def run_sql(sql: str) -> list[dict]:
    """Executes SQL on read-only connection, caps at MAX_ROWS."""
    if BLOCKED_KEYWORDS.search(sql):
        raise PermissionError(
            "Write operations (INSERT, UPDATE, DELETE, DROP, etc.) are not allowed."
        )
    conn = get_readonly_conn()
    try:
        cur = conn.execute(sql)
        rows = cur.fetchmany(MAX_ROWS)
        return [dict(r) for r in rows]
    finally:
        conn.close()


def run_agent(question: str) -> dict:
    """
    Agentic loop:
    1. Build system prompt with schema.
    2. Ask LLM for SQL.
    3. Run SQL; on error feed error back and retry (max 3 attempts).
    Returns dict with keys: sql, rows, columns, answer, attempts, error.
    """
    schema = get_schema()

    system_prompt = f"""You are a read-only SQL agent for a SQLite database.

DATABASE SCHEMA:
{schema}

RULES:
- Only write SELECT statements. Never write INSERT, UPDATE, DELETE, DROP, ALTER, or any write operation.
- Always wrap your SQL in a ```sql ... ``` code block.
- Limit results to {MAX_ROWS} rows using LIMIT if needed.
- If the question asks for data that does not exist in the schema, reply with exactly: DATA_NOT_AVAILABLE
- After the SQL block, write a short plain-English answer.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": question},
    ]

    last_error = None
    last_sql = None

    for attempt in range(1, MAX_RETRIES + 1):
        llm_response = ask_llm(messages)

        # Check if LLM says data is not available
        if "DATA_NOT_AVAILABLE" in llm_response:
            return {
                "sql": None,
                "rows": [],
                "columns": [],
                "answer": "The data required to answer this question is not available in the database.",
                "attempts": attempt,
                "error": None,
            }

        sql = extract_sql(llm_response)

        if not sql:
            last_error = "No SQL query found in the response."
            messages.append({"role": "assistant", "content": llm_response})
            messages.append({"role": "user", "content": f"Error: {last_error}. Please provide a valid SQL query in a ```sql``` block."})
            continue

        last_sql = sql

        # Block write operations before even trying
        if BLOCKED_KEYWORDS.search(sql):
            return {
                "sql": sql,
                "rows": [],
                "columns": [],
                "answer": "❌ Write operations are not permitted. The database is read-only.",
                "attempts": attempt,
                "error": "Write operation blocked.",
            }

        try:
            rows = run_sql(sql)
            # Extract plain-English answer from LLM response (after the SQL block)
            answer_text = re.sub(r"```sql.*?```", "", llm_response, flags=re.DOTALL).strip()
            columns = list(rows[0].keys()) if rows else []
            return {
                "sql": sql,
                "rows": rows,
                "columns": columns,
                "answer": answer_text or "Query executed successfully.",
                "attempts": attempt,
                "error": None,
            }
        except PermissionError as e:
            return {
                "sql": sql,
                "rows": [],
                "columns": [],
                "answer": f"❌ {str(e)}",
                "attempts": attempt,
                "error": str(e),
            }
        except Exception as e:
            last_error = str(e)
            messages.append({"role": "assistant", "content": llm_response})
            messages.append({
                "role": "user",
                "content": f"The SQL query failed with this error:\n{last_error}\nPlease fix the SQL and try again.",
            })

    # All retries exhausted
    return {
        "sql": last_sql,
        "rows": [],
        "columns": [],
        "answer": f"❌ Failed after {MAX_RETRIES} attempts.",
        "attempts": MAX_RETRIES,
        "error": last_error,
    }
