import subprocess
import sys

from datetime import datetime, timezone

from app.db import (
    get_connection,
    initialize_database,
)


STEPS = [
    ("Repository Scan", "app.repo_scanner"),
    ("Advisory Scan", "app.advisory_scanner"),
    ("Member Scan", "app.member_scanner"),
    ("Contribution Scan", "app.contribution_scanner"),
    ("Contribution Scoring", "app.score_engine"),
    ("Access Recommendations", "app.access_recommender"),
]


def create_scan_run():
    started_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO scan_runs (
                started_at,
                status,
                repository_count
            )
            VALUES (?, ?, ?)
            """,
            (
                started_at,
                "RUNNING",
                0,
            ),
        )

        conn.commit()

        return cursor.lastrowid


def complete_scan_run(
    run_id,
    status,
    error_message=None,
):
    completed_at = datetime.now(
        timezone.utc
    ).isoformat()

    with get_connection() as conn:
        repository_count = conn.execute(
            """
            SELECT COUNT(*)
            FROM repositories
            """
        ).fetchone()[0]

        conn.execute(
            """
            UPDATE scan_runs
            SET
                completed_at = ?,
                status = ?,
                repository_count = ?,
                error_message = ?
            WHERE run_id = ?
            """,
            (
                completed_at,
                status,
                repository_count,
                error_message,
                run_id,
            ),
        )

        conn.commit()


def run_step(name, module):
    print(f"\n{'=' * 60}")
    print(f"RUNNING: {name}")
    print(f"{'=' * 60}")

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            module,
        ],
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{name} failed"
        )

    print(f"COMPLETED: {name}")


def main():
    initialize_database()

    run_id = create_scan_run()

    print(
        "\nGitHub Organization Security "
        "& Access Hygiene Automation"
    )

    print(f"Scan Run ID: {run_id}")
    print("Starting full scan...")

    try:
        for name, module in STEPS:
            run_step(
                name,
                module,
            )

        complete_scan_run(
            run_id,
            "SUCCESS",
        )

        print("\n" + "=" * 60)
        print(
            "AUTOMATION COMPLETED SUCCESSFULLY"
        )
        print("=" * 60)

        print(
            f"Scan Run ID: {run_id}"
        )

        print(
            "Run dashboard with:"
        )

        print(
            "python -m streamlit "
            "run app/dashboard.py"
        )

    except Exception as error:
        complete_scan_run(
            run_id,
            "FAILED",
            str(error),
        )

        print(
            f"\nAUTOMATION FAILED: {error}"
        )

        sys.exit(1)


if __name__ == "__main__":
    main()