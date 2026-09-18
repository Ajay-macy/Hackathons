"""
Simple SQLite Database Module for Hackathon MVP
Stores profile analyses with data source tracking.
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Place DB file in the project directory
DB_PATH = Path(__file__).parent / "analyses.db"


def get_db_connection() -> sqlite3.Connection:
    """Create and return a database connection with dictionary cursor support."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize the SQLite database schema if it doesn't already exist."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_url TEXT NOT NULL,
                username TEXT NOT NULL,
                business_name TEXT,
                category TEXT,
                analysis_json TEXT NOT NULL,
                source TEXT NOT NULL,
                data_source TEXT DEFAULT 'instagram_public_scraper',
                created_at TEXT NOT NULL
            )
            """
        )
        # Handle schema migration if table existed without data_source column
        try:
            cursor.execute("ALTER TABLE analyses ADD COLUMN data_source TEXT DEFAULT 'instagram_public_scraper'")
        except sqlite3.OperationalError:
            # Column already exists
            pass
        conn.commit()


def save_analysis(
    profile_url: str,
    username: str,
    business_name: str,
    category: str,
    analysis_data: Dict[str, Any],
    source: str,
    data_source: str = "instagram_public_scraper",
) -> int:
    """Save an analysis record to the database and return its new ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        now = datetime.utcnow().isoformat()
        cursor.execute(
            """
            INSERT INTO analyses (
                profile_url,
                username,
                business_name,
                category,
                analysis_json,
                source,
                data_source,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                profile_url,
                username,
                business_name,
                category,
                json.dumps(analysis_data),
                source,
                data_source,
                now,
            ),
        )
        conn.commit()
        return cursor.lastrowid or 0


def get_recent_analyses(limit: int = 10) -> List[Dict[str, Any]]:
    """Retrieve recent analyses for quick inspection or frontend history."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, profile_url, username, business_name, category, analysis_json, source, data_source, created_at
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )
        rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append(
                {
                    "id": row["id"],
                    "profile_url": row["profile_url"],
                    "username": row["username"],
                    "business_name": row["business_name"],
                    "category": row["category"],
                    "analysis": json.loads(row["analysis_json"]),
                    "source": row["source"],
                    "data_source": row["data_source"] if "data_source" in row.keys() else "instagram_public_scraper",
                    "created_at": row["created_at"],
                }
            )
        return results
