"""Main sync orchestration logic."""

import asyncio
import json
from pathlib import Path

from petty_sync.client import GitHubClient
from petty_sync.config import Config
from petty_sync.models import SyncResult

FOLLOWERS_FILE = "followers.json"
FOLLOWING_FILE = "following.json"
FANS_FILE = "fans.json"
NON_FOLLOWERS_FILE = "non_followers.json"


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

    client = GitHubClient(config)

    current_followers = await client.get_followers()
    current_following = await client.get_following()

    result.current_count = len(current_followers)

    # People who follow you but you don't follow back
    result.fans = sorted(current_followers - current_following)

    # People you follow who don't follow you back
    result.non_followers = sorted(current_following - current_followers)

    if not previous_followers:
        print(
            f"[first-run] Saving {len(current_followers)} followers, "
            f"{len(current_following)} following."
        )
        store.save(FOLLOWERS_FILE, current_followers)
        store.save(FOLLOWING_FILE, current_following)
        store.save(FANS_FILE, set(result.fans))
        store.save(NON_FOLLOWERS_FILE, set(result.non_followers))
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

    # Persist all four lists every run
    store.save(FOLLOWERS_FILE, current_followers)
    store.save(FOLLOWING_FILE, current_following)
    store.save(FANS_FILE, set(result.fans))
    store.save(NON_FOLLOWERS_FILE, set(result.non_followers))

    return result


async def unfollow_batch(config: Config, limit: int = 200) -> None:
    """Unfollow a batch of non-followers and update the JSON list."""
    store = StateStore(config.data_dir)
    non_followers = store.load(NON_FOLLOWERS_FILE)

    print(f"[batch] Loaded {len(non_followers)} non-followers from {NON_FOLLOWERS_FILE}")

    if not non_followers:
        print("[batch] Nothing to do. List is empty.")
        return

    # Take the first N users (sorted for determinism)
    batch = sorted(non_followers)[:limit]
    print(f"[batch] Processing {len(batch)} users (limit={limit}):")
    for i, user in enumerate(batch, 1):
        print(f"  {i:>3}. {user}")

    print(f"[batch] Unfollowing with {config.request_delay}s delay between requests...")

    client = GitHubClient(config)
    succeeded: list[str] = []
    failed: list[str] = []

    for i, username in enumerate(batch, 1):
        ok = await client.unfollow(username)
        if ok:
            succeeded.append(username)
            print(f"  [{i:>3}/{len(batch)}] ✅ Unfollowed: {username}")
        else:
            failed.append(username)
            print(f"  [{i:>3}/{len(batch)}] ❌ Failed:     {username}")
        await asyncio.sleep(config.request_delay)

    # Remove successful ones from the saved list
    remaining = non_followers - set(succeeded)
    store.save(NON_FOLLOWERS_FILE, remaining)

    print("\n[batch] === Summary ===")
    print(f"[batch] Attempted : {len(batch)}")
    print(f"[batch] Succeeded : {len(succeeded)}")
    print(f"[batch] Failed    : {len(failed)}")
    print(f"[batch] Remaining : {len(remaining)}")
    print(f"[batch] File updated: {NON_FOLLOWERS_FILE}")
