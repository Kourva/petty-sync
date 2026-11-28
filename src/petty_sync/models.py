"""Data models for the sync engine."""

from dataclasses import dataclass, field


@dataclass
class SyncResult:
    """Outcome of a single sync run."""

    previous_count: int = 0
    current_count: int = 0
    traitors: list[str] = field(default_factory=list)
    unfollowed: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    new_followers: list[str] = field(default_factory=list)
    fans: list[str] = field(default_factory=list)
    non_followers: list[str] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return bool(self.traitors or self.new_followers)
