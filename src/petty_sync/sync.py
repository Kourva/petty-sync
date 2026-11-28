"""Main sync orchestration logic."""

import json
from pathlib import Path

from petty_sync.client import GitHubClient
from petty_sync.config import Config
from petty_sync.models import SyncResult

FOLLOWERS_FILE = "followers.json"


class StateStore:
    """Handles reading/writing JSON state files."""

    def __init__(self, data_dir: str) -> None:
        self._dir = Path(data_dir)
        self._dir.mkdir(parents=True, exist_ok=True)

    def _path(self, filename: str) -> Path:
        return self._dir / filename

    def load(self, filename: str) -> set[str]:
        """Load a set of usernames from a JSON file."""
        path = self._path(filename)
        if not path.exists():
            return set()
        with path.open() as f:
            return set(json.load(f))

    def save(self, filename: str, usernames: set[str]) -> None:
        """Save a set of usernames to a JSON file (sorted for stability)."""
        path = self._path(filename)
        with path.open("w") as f:
            json.dump(sorted(usernames), f, indent=2)
            f.write("\n")


async def run_sync(config: Config) -> SyncResult:
    """Execute a full sync cycle."""
    store = StateStore(config.data_dir)
    result = SyncResult()

    previous_followers = store.load(FOLLOWERS_FILE)
    result.previous_count = len(previous_followers)

    async with GitHubClient(config) as client:
        current_followers = await client.get_followers()
        result.current_count = len(current_followers)

        if not previous_followers:
            print(f"[first-run] Saving {len(current_followers)} followers.")
            store.save(FOLLOWERS_FILE, current_followers)
            return result

        result.traitors = sorted(previous_followers - current_followers)
        result.new_followers = sorted(current_followers - previous_followers)

        if result.traitors:
            print(f"[traitors] Found {len(result.traitors)}: {result.traitors}")
            succeeded, failed = await client.unfollow_many(result.traitors)
            result.unfollowed = succeeded
            result.failed = failed
            print(f"[traitors] Unfollowed {len(succeeded)}, failed {len(failed)}")
        else:
            print("[traitors] None. Peace prevails. ✌️")

        store.save(FOLLOWERS_FILE, current_followers)

    return result
