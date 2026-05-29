from dataclasses import dataclass, field
from typing import Dict, Any

@dataclass
class User:
    username: str
    quota: int
    executed_count: int = 0

    def has_remaining_quota(self) -> bool:
        """Checks if the user has not exceeded their execution quota."""
        return self.executed_count < self.quota

    def increment_executed(self) -> None:
        """Increments the count of executed tasks for this user."""
        self.executed_count += 1

    def decrement_executed(self) -> None:
        """Decrements the count of executed tasks for this user (e.g. on task failure)."""
        if self.executed_count > 0:
            self.executed_count -= 1

    def reset_quota(self) -> None:
        """Resets the executed task count (e.g., daily reset)."""
        self.executed_count = 0


@dataclass
class Task:
    user: str  # Username of the owner of this task
    time: str  # Scheduled execution time in "HH:MM" format
    action: str  # Action type, e.g., 'sync', 'backup', 'delete'
    target: str  # Target path for the action
    params: Dict[str, Any] = field(default_factory=dict)  # Configurable optional parameters

    def __post_init__(self) -> None:
        # Simple validation for time format (HH:MM)
        if len(self.time) != 5 or self.time[2] != ':':
            raise ValueError(f"Invalid time format: '{self.time}'. Must be HH:MM.")
