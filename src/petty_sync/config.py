"""Configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Config:
    """Immutable config for the sync engine."""

    token: str
    username: str
    data_dir: str = "data"
    per_page: int = 100
    request_delay: float = 0.5

    @classmethod
    def from_env(cls) -> Self:
        """Load config from environment variables."""
        token = os.getenv("USER_PAT")
        if not token:
            raise ValueError("USER_PAT environment variable is required")

        username = os.getenv("GITHUB_REPOSITORY_OWNER")
        if not username:
            raise ValueError("GITHUB_REPOSITORY_OWNER environment variable is required")

        return cls(
            token=token,
            username=username,
            data_dir=os.getenv("DATA_DIR", "data"),
        )
