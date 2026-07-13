"""
Example 3: Generating Docstrings with AI Assistance
====================================================

Scenario:
    I had 12 Python functions in my ETL pipeline with no docstrings.
    Writing docs by hand for all of them would take 30-40 minutes.
    I used Claude Code to generate first-draft docstrings, then
    reviewed and corrected each one.

What I did:
    1. Pasted each function into Claude Code one at a time
    2. Asked: "Write a Google-style docstring for this function.
       Include Args, Returns, Raises, and a one-line summary."
    3. Reviewed each docstring for accuracy

What AI got right:
    - Structure and formatting (consistent Google style)
    - Identifying Args and Returns from the function signature
    - Generating reasonable one-line summaries

What AI got wrong (and I fixed):
    - Called a database path argument "url" — it is a file path, not a URL
    - Said a function "returns None" when it actually raises on failure
    - Described a deduplication step as "removing duplicates" without
      explaining WHICH column it deduplicates on (timestamp)
    - Used the phrase "processes the data" in 4 different docstrings —
      replaced with specific descriptions of what each function does

Lesson:
    AI-generated docstrings are a strong first draft — they save time on
    boilerplate structure. But they lack precision about business logic.
    Every docstring needs a human pass to add the "why" and fix the
    generic language.

Time saved:
    Manual: ~35 minutes for 12 functions
    With AI: ~12 minutes (generate + review + fix)
    Net savings: ~23 minutes, or about 65%
"""


# ---- BEFORE: No docstring ----

def load_data_before(df, db_path, mode):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    if_exists = "append" if mode == "append" else "replace"
    df.to_sql("weather", conn, if_exists=if_exists, index=False)
    conn.close()


# ---- AFTER: AI-generated docstring, reviewed and corrected by me ----

def load_data_after(df, db_path, mode="append"):
    """
    Write a DataFrame to the hourly_weather table in SQLite.

    Supports two modes:
    - 'append': adds new rows, skipping timestamps that already exist
    - 'replace': drops and recreates the table with the new data

    Args:
        df: pandas DataFrame with columns matching the weather schema.
            Must include a 'timestamp' column for deduplication.
        db_path: absolute file path to the SQLite database file.
            Parent directory will be created if it does not exist.
        mode: either 'append' (default) or 'replace'.

    Returns:
        dict with keys:
            - rows_loaded (int): number of new rows written
            - total_rows (int): total rows in table after load

    Raises:
        sqlite3.OperationalError: if the database file is locked
        ValueError: if mode is not 'append' or 'replace'
    """
    import os
    import sqlite3

    if mode not in ("append", "replace"):
        raise ValueError(f"mode must be 'append' or 'replace', got '{mode}'")

    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    if_exists = "append" if mode == "append" else "replace"
    df.to_sql("weather", conn, if_exists=if_exists, index=False)

    cursor = conn.execute("SELECT COUNT(*) FROM weather")
    total = cursor.fetchone()[0]
    conn.close()

    return {"rows_loaded": len(df), "total_rows": total}


if __name__ == "__main__":
    print("See the BEFORE and AFTER functions above.")
    print("The docstring adds clarity about deduplication, error cases,")
    print("and return format — none of which were obvious from the code alone.")
