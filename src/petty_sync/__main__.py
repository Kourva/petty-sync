"""Allow `python -m petty_sync` execution."""

import asyncio
import sys

from petty_sync.config import Config
from petty_sync.report import build_report
from petty_sync.sync import run_sync


def main() -> int:
    try:
        config = Config.from_env()
    except ValueError as e:
        print(f"[error] {e}", file=sys.stderr)
        return 1

    if len(sys.argv) > 1 and sys.argv[1] == "report":
        build_report(config)
        return 0

    result = asyncio.run(run_sync(config))
    print("\n=== Summary ===")
    print(f"Previous followers : {result.previous_count}")
    print(f"Current followers  : {result.current_count}")
    print(f"Fans (don't follow back): {len(result.fans)}")
    print(f"Non-followers (you follow, they don't): {len(result.non_followers)}")
    print(f"Traitors detected  : {len(result.traitors)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
