import sqlite3
from pathlib import Path


DB_PATH = Path("data/github_security.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS repositories (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                full_name TEXT NOT NULL UNIQUE,
                html_url TEXT,
                archived INTEGER NOT NULL,
                fork INTEGER NOT NULL,
                default_branch TEXT,
                updated_at TEXT,
                scanned_at TEXT NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS scan_runs (
                run_id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at TEXT NOT NULL,
                completed_at TEXT,
                status TEXT NOT NULL,
                repository_count INTEGER DEFAULT 0,
                error_message TEXT
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS advisories (
                alert_id INTEGER PRIMARY KEY,
                repo_name TEXT NOT NULL,
                severity TEXT,
                package_name TEXT,
                state TEXT,
                created_at TEXT,
                age_days INTEGER,
                scanned_at TEXT NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS members (
                repo_name TEXT NOT NULL,
                username TEXT NOT NULL,
                permission TEXT NOT NULL,
                source TEXT NOT NULL,
                scanned_at TEXT NOT NULL,
                PRIMARY KEY (repo_name, username)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contributions (
                repo_name TEXT NOT NULL,
                username TEXT NOT NULL,
                commit_count INTEGER DEFAULT 0,
                pr_opened INTEGER DEFAULT 0,
                pr_merged INTEGER DEFAULT 0,
                reviews INTEGER DEFAULT 0,
                last_activity TEXT,
                source TEXT,
                scanned_at TEXT NOT NULL,
                PRIMARY KEY (repo_name, username)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contribution_scores (
                repo_name TEXT NOT NULL,
                username TEXT NOT NULL,
                score INTEGER NOT NULL,
                score_source TEXT NOT NULL,
                calculated_at TEXT NOT NULL,
                PRIMARY KEY (repo_name, username)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS access_recommendations (
                repo_name TEXT NOT NULL,
                username TEXT NOT NULL,
                permission TEXT NOT NULL,
                score INTEGER NOT NULL,
                recommendation TEXT NOT NULL,
                reason TEXT NOT NULL,
                source TEXT NOT NULL,
                generated_at TEXT NOT NULL,
                PRIMARY KEY (repo_name, username)
            )
            """
        )

        conn.commit()