from datetime import datetime, timezone

from app.config import GITHUB_ORG
from app.github_client import github
from app.db import get_connection, initialize_database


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
                "sort": "updated",
            },
        )

        batch = response.json()

        if not batch:
            break

        repositories.extend(batch)
        page += 1

    return repositories


def save_repositories(repositories):
    scanned_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        for repo in repositories:
            conn.execute(
                """
                INSERT INTO repositories (
                    id,
                    name,
                    full_name,
                    html_url,
                    archived,
                    fork,
                    default_branch,
                    updated_at,
                    scanned_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(full_name) DO UPDATE SET
                    name = excluded.name,
                    html_url = excluded.html_url,
                    archived = excluded.archived,
                    fork = excluded.fork,
                    default_branch = excluded.default_branch,
                    updated_at = excluded.updated_at,
                    scanned_at = excluded.scanned_at
                """,
                (
                    repo["id"],
                    repo["name"],
                    repo["full_name"],
                    repo["html_url"],
                    int(repo["archived"]),
                    int(repo["fork"]),
                    repo.get("default_branch"),
                    repo.get("updated_at"),
                    scanned_at,
                ),
            )

        conn.commit()


if __name__ == "__main__":
    initialize_database()

    repositories = get_all_repositories()
    save_repositories(repositories)

    print(f"Organization: {GITHUB_ORG}")
    print(f"Repositories found: {len(repositories)}")
    print("Repository data saved successfully.")