import time

import requests

from app.config import GITHUB_TOKEN


class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: str):
        self.session = requests.Session()

        self.session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }
        )

    def get(self, endpoint: str, params: dict | None = None):
        response = self.session.get(
            f"{self.BASE_URL}{endpoint}",
            params=params,
            timeout=30,
        )

        remaining = response.headers.get(
            "X-RateLimit-Remaining"
        )

        reset = response.headers.get(
            "X-RateLimit-Reset"
        )

        if remaining is not None:
            remaining = int(remaining)

            if remaining < 20 and reset:
                reset_time = int(reset)
                sleep_for = max(
                    reset_time - int(time.time()) + 2,
                    0,
                )

                print(
                    f"GitHub API rate limit low "
                    f"({remaining} remaining). "
                    f"Waiting {sleep_for} seconds..."
                )

                time.sleep(sleep_for)

        response.raise_for_status()

        return response


github = GitHubClient(GITHUB_TOKEN)