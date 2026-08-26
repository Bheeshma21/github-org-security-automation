import os
from datetime import datetime, timezone

from app.config import GITHUB_ORG
from app.github_client import github
from app.db import get_connection


REMOVAL_THRESHOLD = 20
NEW_REPO_DAYS = 30


def get_org_owners():
    owners = set()

    try:
        response = github.get(
            f"/orgs/{GITHUB_ORG}/members",
            params={
                "role": "admin",
                "per_page": 100,
            },
        )

        for user in response.json():
            owners.add(user["login"])

    except Exception:
        pass

    configured_owners = os.getenv(
        "GITHUB_ORG_OWNERS",
        "",
    )

    for owner in configured_owners.split(","):
        owner = owner.strip()

        if owner:
            owners.add(owner)

    return owners


def is_bot(username):
    username = username.lower()

    return (
        username.endswith("[bot]")
        or "bot" in username
        or "service" in username
    )


def get_repo_metadata(repo_name):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                archived,
                fork,
                updated_at
            FROM repositories
            WHERE name = ?
            """,
            (repo_name,),
        ).fetchone()

    if not row:
        return {
            "archived": False,
            "fork": False,
            "updated_at": None,
        }

    return {
        "archived": bool(row[0]),
        "fork": bool(row[1]),
        "updated_at": row[2],
    }


def get_repo_member_count(repo_name):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT COUNT(*)
            FROM members
            WHERE repo_name = ?
            """,
            (repo_name,),
        ).fetchone()[0]


def get_ranked_members():
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT
                m.repo_name,
                m.username,
                m.permission,
                s.score,
                s.score_source
            FROM members m
            JOIN contribution_scores s
              ON m.repo_name = s.repo_name
             AND m.username = s.username
            ORDER BY
                m.repo_name,
                s.score DESC
            """
        ).fetchall()


def generate_recommendation(
    repo_name,
    username,
    permission,
    score,
    owners,
):
    if username in owners:
        return (
            "KEEP",
            "Organization owner protected from removal",
        )

    if is_bot(username):
        return (
            "REVIEW",
            "Bot or service account requires manual review",
        )

    if permission == "admin":
        return (
            "REVIEW",
            "Admin access requires human review",
        )

    metadata = get_repo_metadata(repo_name)

    if metadata["archived"]:
        return (
            "REVIEW",
            "Archived repository: inactivity is expected",
        )

    if metadata["fork"]:
        return (
            "REVIEW",
            "Forked repository: contribution may occur upstream",
        )

    member_count = get_repo_member_count(repo_name)

    if member_count <= 1:
        return (
            "KEEP",
            "Single-contributor repository protected",
        )

    updated_at = metadata["updated_at"]

    if updated_at:
        try:
            updated = datetime.fromisoformat(
                updated_at.replace("Z", "+00:00")
            )

            repo_age_days = (
                datetime.now(timezone.utc)
                - updated
            ).days

            if repo_age_days <= NEW_REPO_DAYS:
                return (
                    "KEEP",
                    "Brand-new repository: insufficient activity history",
                )

        except Exception:
            pass

    if score < REMOVAL_THRESHOLD:
        return (
            "SUGGEST_REMOVAL",
            f"Contribution score {score} is below threshold "
            f"{REMOVAL_THRESHOLD}",
        )

    return (
        "KEEP",
        "Contribution level justifies current access",
    )


def save_recommendation(
    repo_name,
    username,
    permission,
    score,
    recommendation,
    reason,
    source,
):
    generated_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO access_recommendations (
                repo_name,
                username,
                permission,
                score,
                recommendation,
                reason,
                source,
                generated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(repo_name, username) DO UPDATE SET
                permission = excluded.permission,
                score = excluded.score,
                recommendation = excluded.recommendation,
                reason = excluded.reason,
                source = excluded.source,
                generated_at = excluded.generated_at
            """,
            (
                repo_name,
                username,
                permission,
                score,
                recommendation,
                reason,
                source,
                generated_at,
            ),
        )

        conn.commit()


if __name__ == "__main__":
    owners = get_org_owners()
    members = get_ranked_members()

    print(
        "Protected org owners:",
        ", ".join(sorted(owners))
        if owners
        else "NONE",
    )

    print(
        f"Removal threshold: "
        f"{REMOVAL_THRESHOLD}/100\n"
    )

    for (
        repo_name,
        username,
        permission,
        score,
        score_source,
    ) in members:

        recommendation, reason = generate_recommendation(
            repo_name,
            username,
            permission,
            score,
            owners,
        )

        save_recommendation(
            repo_name,
            username,
            permission,
            score,
            recommendation,
            reason,
            score_source,
        )

        print(
            f"{repo_name} | "
            f"{username} | "
            f"permission={permission} | "
            f"score={score} | "
            f"recommendation={recommendation} | "
            f"reason={reason} | "
            f"source={score_source}"
        )

    print("\nAccess recommendations saved successfully.")