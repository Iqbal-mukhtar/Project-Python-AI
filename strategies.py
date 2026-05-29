import asyncio
from abc import ABC, abstractmethod
from typing import Any, Dict

class BaseActionStrategy(ABC):
    """Abstract base class for all task action strategies."""

    @abstractmethod
    async def execute(self, user: str, target: str, params: Dict[str, Any]) -> None:
        """Executes the action strategy asynchronously.

        Args:
            user: The username of the initiator.
            target: The target path or identifier.
            params: Dictionary of optional configurations.
        """
        pass


class SyncActionStrategy(BaseActionStrategy):
    """Strategy to synchronize directories/files."""

    async def execute(self, user: str, target: str, params: Dict[str, Any]) -> None:
        mode = params.get("mode", "incremental")
        print(f"[Sync] Starting sync for {user} on '{target}' using mode '{mode}'...")
        # Simulate network or disk I/O delay
        await asyncio.sleep(0.5)
        print(f"[Sync] Sync completed successfully for {user} on '{target}'.")


class BackupActionStrategy(BaseActionStrategy):
    """Strategy to backup directories/files."""

    async def execute(self, user: str, target: str, params: Dict[str, Any]) -> None:
        compression = params.get("compression", "gzip")
        print(f"[Backup] Starting backup for {user} to '{target}' with '{compression}' compression...")
        # Simulate backup I/O delay
        await asyncio.sleep(0.8)
        print(f"[Backup] Backup created successfully at '{target}'.")


class DeleteActionStrategy(BaseActionStrategy):
    """Strategy to delete files or clear temp folders."""

    async def execute(self, user: str, target: str, params: Dict[str, Any]) -> None:
        recursive = params.get("recursive", False)
        print(f"[Delete] Deleting target '{target}' for {user} (recursive={recursive})...")
        # Simulate delete I/O delay
        await asyncio.sleep(0.3)
        print(f"[Delete] Target '{target}' successfully deleted.")
