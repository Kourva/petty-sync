"""Petty Sync — async GitHub follower synchronization engine."""

from petty_sync.config import Config
from petty_sync.models import SyncResult
from petty_sync.sync import run_sync

__all__ = ["Config", "SyncResult", "run_sync"]
__version__ = "0.1.0"
