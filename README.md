# petty-sync

Async GitHub follower synchronization engine. Tracks who unfollows you and returns the favor — politely, with state persistence and zero dependencies.

## Features

- **Zero dependencies** — only Python standard library
- Async via `asyncio.to_thread` wrapping `urllib.request`
- Pagination-aware GitHub API client
- Stateful: remembers previous followers between runs
- Ruff-formatted, type-hinted
- Runs on GitHub Actions every 6 hours

## Setup

1. Create a **classic** PAT with `user:follow` scope.
2. Add it as repo secret `USER_PAT`.
3. Enable Actions and run the workflow once manually.

## Structure

- `src/petty_sync/client.py` — GitHub API wrapper (stdlib only)
- `src/petty_sync/sync.py` — orchestration + state
- `src/petty_sync/config.py` — env-based config
- `data/followers.json` — persisted state (auto-committed)

## Notes

- `GITHUB_REPOSITORY_OWNER` is automatically set by Actions.
- First run only saves your follower list; traitor detection starts on the second run.
