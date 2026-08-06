# ============================================================
# database.py
# Handles saving and retrieving screening results using SQLite
# ============================================================

import sqlite3   # built-in Python module — no install needed
import pandas as pd
from datetime import datetime


DB_PATH = "results.db"  # the database file will be created here


def init_db():
    """
    Creates the database and the results table if they don't exist.
    Think of this like creating a spreadsheet with column headers.
    """

    # connect() creates the file if it doesn't exist
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()  # cursor lets us run SQL commands

    # CREATE TABLE IF NOT EXISTS — only creates if not already there
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS screening_results (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_name     TEXT,
            score           REAL,
            matching_skills TEXT,
            missing_skills  TEXT,
            screened_at     TEXT
        )
    """)

    conn.commit()   # save the changes
    conn.close()    # close the connection


def save_result(resume_name: str, score: float,
                matching_skills: list, missing_skills: list):
    """
    Saves one screening result into the database.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Convert lists to comma-separated strings for storage
    matching_str = ", ".join(matching_skills)
    missing_str = ", ".join(missing_skills)

    # Get current date and time as a string
    screened_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO screening_results
        (resume_name, score, matching_skills, missing_skills, screened_at)
        VALUES (?, ?, ?, ?, ?)
    """, (resume_name, score, matching_str, missing_str, screened_at))
    # The ? placeholders prevent SQL injection — a security best practice

    conn.commit()
    conn.close()


def get_all_results() -> pd.DataFrame:
    """
    Retrieves all saved results and returns them as a Pandas DataFrame.
    """
    conn = sqlite3.connect(DB_PATH)

    # pd.read_sql_query runs SQL and returns a DataFrame directly
    df = pd.read_sql_query(
        "SELECT * FROM screening_results ORDER BY score DESC",
        conn
    )

    conn.close()
    return df


def clear_results():
    """
    Deletes all records from the results table.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM screening_results")
    conn.commit()
    conn.close()
