from datetime import datetime, timedelta, timezone

import requests

from app.config import GITHUB_ORG
from app.github_client import github
from app.db import get_connection


LOOKBACK_DAYS = 365


def get_members():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT repo_name, username
            FROM members
            ORDER BY repo_name, username
            """
        ).fetchall()

    return rows


def parse_dt(value):
    if not value:
        return None

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def get_commit_activity(repo_name, username):
    since = (
        datetime.now(timezone.utc) - timedelta(days=LOOKBACK_DAYS)
    ).isoformat()

    commits = []
    page = 1

    while True:
        try:
            response = github.get(
                f"/repos/{GITHUB_ORG}/{repo_name}/commits",
                params={
                    "author": username,
                    "since": since,
                    "per_page": 100,
                    "page": page,
                },
            )

        except requests.HTTPError as error:
            if (
                error.response is not None
                and error.response.status_code == 409
            ):
                return 0, None, "EMPTY_REPO"

            raise

        batch = response.json()

        if not batch:
            break

        commits.extend(batch)
        page += 1

    last_activity = None

    for commit in commits:
        commit_date = (
            commit.get("commit", {})
            .get("author", {})
            .get("date")
        )

        dt = parse_dt(commit_date)

        if dt and (last_activity is None or dt > last_activity):
            last_activity = dt

    return len(commits), last_activity, "LIVE"


def get_pull_request_activity(repo_name, username):
    since = datetime.now(timezone.utc) - timedelta(days=LOOKBACK_DAYS)

    prs = []
    page = 1

    while True:
        response = github.get(
            f"/repos/{GITHUB_ORG}/{repo_name}/pulls",
            params={
                "state": "all",
                "per_page": 100,
                "page": page,
                "sort": "updated",
                "direction": "desc",
            },
        )

        batch = response.json()

        if not batch:
            break

        prs.extend(batch)

        oldest_updated = batch[-1].get("updated_at")

        if oldest_updated:
            oldest = parse_dt(oldest_updated)

            if oldest and oldest < since:
                break

        page += 1

    opened = 0
    merged = 0
    reviews = 0
    last_activity = None

    for pr in prs:
        created = parse_dt(pr.get("created_at"))

        if created and created >= since:
            if pr.get("user", {}).get("login") == username:
                opened += 1

                if pr.get("merged_at"):
                    merged += 1

                if last_activity is None or created > last_activity:
                    last_activity = created

        try:
            response = github.get(
                f"/repos/{GITHUB_ORG}/{repo_name}/pulls/{pr['number']}/reviews"
            )

            for review in response.json():
                review_user = review.get("user", {}).get("login")
                submitted = parse_dt(review.get("submitted_at"))

                if (
                    review_user == username
                    and submitted
                    and submitted >= since
                ):
                    reviews += 1

                    if (
                        last_activity is None
                        or submitted > last_activity
                    ):
                        last_activity = submitted

        except Exception:
            pass

    return opened, merged, reviews, last_activity


def save_contribution(
    repo_name,
    username,
    commit_count,
    pr_opened,
    pr_merged,
    reviews,
    last_activity,
    source,
):
    scanned_at = datetime.now(timezone.utc).isoformat()

    last_activity_value = (
        last_activity.isoformat()
        if last_activity
        else None
    )

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO contributions (
                repo_name,
                username,
                commit_count,
                pr_opened,
                pr_merged,
                reviews,
                last_activity,
                source,
                scanned_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(repo_name, username) DO UPDATE SET
                commit_count = excluded.commit_count,
                pr_opened = excluded.pr_opened,
                pr_merged = excluded.pr_merged,
                reviews = excluded.reviews,
                last_activity = excluded.last_activity,
                source = excluded.source,
                scanned_at = excluded.scanned_at
            """,
            (
                repo_name,
                username,
                commit_count,
                pr_opened,
                pr_merged,
                reviews,
                last_activity_value,
                source,
                scanned_at,
            ),
        )

        conn.commit()


if __name__ == "__main__":
    members = get_members()

    for repo_name, username in members:
        try:
            commit_count, commit_last, source = get_commit_activity(
                repo_name,
                username,
            )

            (
                pr_opened,
                pr_merged,
                reviews,
                pr_last,
            ) = get_pull_request_activity(
                repo_name,
                username,
            )

            last_activity = commit_last

            if pr_last and (
                last_activity is None
                or pr_last > last_activity
            ):
                last_activity = pr_last

            save_contribution(
                repo_name,
                username,
                commit_count,
                pr_opened,
                pr_merged,
                reviews,
                last_activity,
                source,
            )

            print(
                f"{repo_name} | "
                f"{username} | "
                f"commits={commit_count} | "
                f"prs_opened={pr_opened} | "
                f"prs_merged={pr_merged} | "
                f"reviews={reviews} | "
                f"last_activity={last_activity} | "
                f"source={source}"
            )

        except Exception as error:
            print(
                f"{repo_name} | "
                f"{username} | "
                f"ERROR - {error}"
            )

    print("\nContribution metrics saved successfully.")