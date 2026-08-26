from datetime import datetime, timedelta, timezone

from app.db import get_connection


MOCK_CONTRIBUTIONS = {
    ("hello-world", "dev-user-1"): {
        "commits": 8,
        "pr_opened": 3,
        "pr_merged": 2,
        "reviews": 4,
        "last_activity_days": 20,
    },
    ("foobar", "inactive-dev"): {
        "commits": 0,
        "pr_opened": 0,
        "pr_merged": 0,
        "reviews": 0,
        "last_activity_days": None,
    },
}


def recency_score(last_activity):
    if not last_activity:
        return 0

    last = datetime.fromisoformat(last_activity)
    days = (datetime.now(timezone.utc) - last).days

    if days <= 30:
        return 20
    if days <= 90:
        return 15
    if days <= 180:
        return 10
    if days <= 365:
        return 5

    return 0


def calculate_score(
    commit_count,
    pr_opened,
    pr_merged,
    reviews,
    last_activity,
):
    commit_score = min(commit_count * 2, 30)
    pr_open_score = min(pr_opened * 3, 15)
    pr_merge_score = min(pr_merged * 5, 20)
    review_score = min(reviews * 3, 15)
    recent_score = recency_score(last_activity)

    return min(
        commit_score
        + pr_open_score
        + pr_merge_score
        + review_score
        + recent_score,
        100,
    )


def get_contributions():
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT
                repo_name,
                username,
                commit_count,
                pr_opened,
                pr_merged,
                reviews,
                last_activity
            FROM contributions
            ORDER BY repo_name, username
            """
        ).fetchall()


def save_score(repo_name, username, score, source):
    calculated_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO contribution_scores (
                repo_name,
                username,
                score,
                score_source,
                calculated_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(repo_name, username) DO UPDATE SET
                score = excluded.score,
                score_source = excluded.score_source,
                calculated_at = excluded.calculated_at
            """,
            (
                repo_name,
                username,
                score,
                source,
                calculated_at,
            ),
        )

        conn.commit()


if __name__ == "__main__":
    rows = get_contributions()

    for row in rows:
        (
            repo_name,
            username,
            commits,
            prs_opened,
            prs_merged,
            reviews,
            last_activity,
        ) = row

        key = (repo_name, username)
        source = "LIVE"

        if key in MOCK_CONTRIBUTIONS:
            mock = MOCK_CONTRIBUTIONS[key]

            commits = mock["commits"]
            prs_opened = mock["pr_opened"]
            prs_merged = mock["pr_merged"]
            reviews = mock["reviews"]

            days = mock["last_activity_days"]

            if days is not None:
                last_activity = (
                    datetime.now(timezone.utc)
                    - timedelta(days=days)
                ).isoformat()
            else:
                last_activity = None

            source = "MOCK"

        score = calculate_score(
            commits,
            prs_opened,
            prs_merged,
            reviews,
            last_activity,
        )

        save_score(
            repo_name,
            username,
            score,
            source,
        )

        print(
            f"{repo_name} | "
            f"{username} | "
            f"score={score}/100 | "
            f"source={source}"
        )

    print("\nContribution scores saved successfully.")