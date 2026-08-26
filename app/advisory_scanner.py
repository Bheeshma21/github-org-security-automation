from datetime import datetime, timezone

from app.config import GITHUB_ORG
from app.github_client import github
from app.db import get_connection


MOCK_ALERTS = {
    "hello-world": [
        {
            "number": 1001,
            "state": "open",
            "created_at": "2026-07-10T10:00:00Z",
            "security_advisory": {
                "severity": "high"
            },
            "dependency": {
                "package": {
                    "name": "requests"
                }
            },
        }
    ],
    "foobar": [
        {
            "number": 1002,
            "state": "fixed",
            "created_at": "2026-06-15T09:30:00Z",
            "security_advisory": {
                "severity": "medium"
            },
            "dependency": {
                "package": {
                    "name": "urllib3"
                }
            },
        }
    ],
    "test-888": [
        {
            "number": 1003,
            "state": "open",
            "created_at": "2026-05-20T08:15:00Z",
            "security_advisory": {
                "severity": "critical"
            },
            "dependency": {
                "package": {
                    "name": "django"
                }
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


def get_dependabot_alerts(repo_name):
    try:
        response = github.get(
            f"/repos/{GITHUB_ORG}/{repo_name}/dependabot/alerts",
            params={"per_page": 100},
        )

        return response.json(), False

    except Exception:
        return MOCK_ALERTS.get(repo_name, []), True


def calculate_age(created_at):
    if not created_at:
        return None

    created = datetime.fromisoformat(
        created_at.replace("Z", "+00:00")
    )

    return (datetime.now(timezone.utc) - created).days


def save_advisories(repo_name, alerts):
    scanned_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as conn:
        for alert in alerts:
            advisory = alert.get("security_advisory") or {}
            dependency = alert.get("dependency") or {}

            created_at = alert.get("created_at")

            conn.execute(
                """
                INSERT OR REPLACE INTO advisories (
                    alert_id,
                    repo_name,
                    severity,
                    package_name,
                    state,
                    created_at,
                    age_days,
                    scanned_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    alert["number"],
                    repo_name,
                    advisory.get("severity"),
                    dependency.get("package", {}).get("name"),
                    alert.get("state"),
                    created_at,
                    calculate_age(created_at),
                    scanned_at,
                ),
            )

        conn.commit()


if __name__ == "__main__":
    repositories = get_all_repositories()

    total_alerts = 0

    for repo in repositories:
        repo_name = repo["name"]

        alerts, mocked = get_dependabot_alerts(repo_name)

        save_advisories(repo_name, alerts)

        source = "MOCK" if mocked else "LIVE"

        print(
            f"{repo['full_name']}: "
            f"{len(alerts)} alerts | source={source}"
        )

        total_alerts += len(alerts)

    print(f"Repositories scanned: {len(repositories)}")
    print(f"Total alerts found: {total_alerts}")