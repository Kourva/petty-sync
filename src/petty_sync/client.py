"""Zero-dependency async GitHub API client."""

import asyncio
import json
import urllib.error
import urllib.request
from typing import Self

from petty_sync.config import Config


class GitHubClient:
    """Zero-dependency async wrapper around the GitHub REST API."""

    BASE_URL = "https://api.github.com"

    def __init__(self, config: Config) -> None:
        self._config = config
        self._headers = {
            "Authorization": f"Bearer {config.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "petty-sync/0.1.0",
        }

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        # Nothing to close — urllib requests are per-call.
        pass

    async def _request(
        self, method: str, path: str
    ) -> tuple[int, dict | list | None, dict[str, str]]:
        """Run a blocking urllib request in a thread pool."""
        url = f"{self.BASE_URL}{path}"
        headers = self._headers

        def _blocking() -> tuple[int, dict | list | None, dict[str, str]]:
            req = urllib.request.Request(url, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = resp.read()
                    data = json.loads(body) if body else None
                    return resp.status, data, dict(resp.headers)
            except urllib.error.HTTPError as e:
                body = e.read()
                data = json.loads(body) if body else None
                return e.code, data, dict(e.headers)

        return await asyncio.to_thread(_blocking)

    async def _paginate(self, path: str) -> list[dict]:
        """Fetch all pages of a list endpoint."""
        results: list[dict] = []
        next_path: str | None = path

        while next_path:
            status, data, headers = await self._request("GET", next_path)
            if status != 200:
                raise RuntimeError(f"GitHub API error {status}: {data}")
            results.extend(data)  # type: ignore[arg-type]

            link_header = headers.get("Link", "")
            next_path = None
            for part in link_header.split(","):
                if 'rel="next"' in part:
                    raw_url = part.split(";")[0].strip(" <>")
                    next_path = raw_url.replace(self.BASE_URL, "")
                    break

        return results

    async def get_followers(self) -> set[str]:
        """Fetch the current user's followers as a set of usernames."""
        data = await self._paginate(
            f"/users/{self._config.username}/followers?per_page={self._config.per_page}"
        )
        return {user["login"] for user in data}

    async def get_following(self) -> set[str]:
        """Fetch the current user's following list."""
        data = await self._paginate(
            f"/users/{self._config.username}/following?per_page={self._config.per_page}"
        )
        return {user["login"] for user in data}

    async def unfollow(self, username: str) -> bool:
        """Unfollow a user. Returns True on success."""
        status, _, _ = await self._request("DELETE", f"/user/following/{username}")
        return status in (204, 404)

    async def follow(self, username: str) -> bool:
        """Follow a user. Returns True on success."""
        status, _, _ = await self._request("PUT", f"/user/following/{username}")
        return status == 204

    async def unfollow_many(self, usernames: list[str]) -> tuple[list[str], list[str]]:
        """Unfollow multiple users sequentially with a polite delay."""
        succeeded: list[str] = []
        failed: list[str] = []

        for name in usernames:
            if await self.unfollow(name):
                succeeded.append(name)
            else:
                failed.append(name)
            await asyncio.sleep(self._config.request_delay)

        return succeeded, failed
