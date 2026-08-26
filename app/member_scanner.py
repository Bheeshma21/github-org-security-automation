from datetime import datetime, timezone

from app.config import GITHUB_ORG
from app.github_client import github
from app.db import get_connection


MOCK_COLLABORATORS = {
    "hello-world": [
        {
            "login": "Bheeshma21",
            "permissions": {
                "admin": True,
                "maintain": True,
                "push": True,
                "triage": True,
                "pull": True,
            },
        },
        {
            "login": "dev-user-1",
            "permissions": {
                "admin": False,
                "maintain": False,
                "push": True,
                "triage": True,
                "pull": True,
            },
        },
    ],
    "foobar": [
        {
            "login": "Bheeshma21",
            "permissions": {
                "admin": True,
                "maintain": True,
                "push": True,
                "triage": True,
                "pull": True,
            },
        },
        {
            "login": "inactive-dev",
            "permissions": {
                "admin": False,
                "maintain": False,
                "push": True,
                "triage": False,
                "pull": True,
            },
        },
    ],
    "test-888": [
        {
            "login": "Bheeshma21",
            "permissions": {
                "admin": True,
                "maintain": True,
                "push": True,
                "triage": True,
                "pull": True,
            },
        }
    ],
}


def get_all_repositories():
    repositories = []
    page = 1

    while True:
        response = github.get(
            f"/orgs/{GITHUB_ORG}/repos",
            params={
                "per_page": 100,
                "page": page,
                "type": "all",
            },
        )

        batch = response.json()

        if not batch:
            break

        repositories.extend(batch)
        page += 1

    return repositories


def get_collaborators(repo_name):
    try:
        collaborators = []
        page = 1

        while True:
            response = github.get(
                f"/repos/{GITHUB_ORG}/{repo_name}/collaborators",
                params={
                    "per_page": 100,
                    "page": page,
                    "affiliation": "all",
                },
            )

            batch = response.json()

            if not batch:
                break

            collaborators.extend(batch)
            page += 1

        return collaborators, False

    except Exception:
        return MOCK_COLLABORATORS.get(repo_name, []), True


def get_permission(user):
    permissions = user.get("permissions", {})

    if permissions.get("admin"):
        return "admin"

    if permissions.get("maintain"):
        return "maintain"

    if permissions.get("push"):
        return "write"

    if permissions.get("triage"):
        return "triage"

    return "read"


def save_members(repo_name, collaborators, source):
    scanned_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        for user in collaborators:
            conn.execute(
                """
                INSERT INTO members (
                    repo_name,
                    username,
                    permission,
                    source,
                    scanned_at
                )
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(repo_name, username) DO UPDATE SET
                    permission = excluded.permission,
                    source = excluded.source,
                    scanned_at = excluded.scanned_at
                """,
                (
                    repo_name,
                    user["login"],
                    get_permission(user),
                    source,
                    scanned_at,
                ),
            )

        conn.commit()


if __name__ == "__main__":
    repositories = get_all_repositories()

    for repo in repositories:
        repo_name = repo["name"]

        collaborators, mocked = get_collaborators(repo_name)

        source = "MOCK" if mocked else "LIVE"

        save_members(repo_name, collaborators, source)

        print(f"\nRepository: {repo['full_name']} | source={source}")

        for user in collaborators:
            print(
                f"- {user['login']} | "
                f"permission={get_permission(user)}"
            )

    print("\nMember access data saved successfully.")