import logging
import os
from typing import Dict, Optional, Type
from models import User, Task
from strategies import (
    BaseActionStrategy,
    SyncActionStrategy,
    BackupActionStrategy,
    DeleteActionStrategy,
)

logger = logging.getLogger("TaskScheduler")

class TaskExecutor:
    """Manages the checking, verification, and execution of tasks."""

    def __init__(self, users_db: Dict[str, User], sandbox_dir: Optional[str] = None) -> None:
        self.users_db = users_db
        # Set absolute path for sandbox
        self.sandbox_dir = (
            os.path.abspath(sandbox_dir)
            if sandbox_dir
            else os.path.abspath(os.path.join(os.getcwd(), "sandbox"))
        )
        
        # Ensure sandbox directory exists
        os.makedirs(self.sandbox_dir, exist_ok=True)

        # Register strategies
        self.strategies: Dict[str, BaseActionStrategy] = {
            "sync": SyncActionStrategy(),
            "backup": BackupActionStrategy(),
            "delete": DeleteActionStrategy(),
        }

    def _is_path_safe(self, target_path: str) -> bool:
        """Verifies if the target path is inside the sandboxed directory to prevent directory traversal."""
        # Clean target path and convert to absolute
        abs_target = os.path.abspath(target_path)
        # Check if the target is within the sandbox_dir prefix
        common_path = os.path.commonpath([self.sandbox_dir, abs_target])
        return common_path == self.sandbox_dir

    async def execute_task(self, task: Task) -> bool:
        """Verifies quota, safety constraints, and executes the task strategy."""
        username = task.user
        user = self.users_db.get(username)

        # 1. Verify user exists
        if not user:
            logger.error(f"Execution failed: User '{username}' does not exist.")
            return False

        # 2. Check quota limit
        if not user.has_remaining_quota():
            logger.warning(f"Quota Exceeded: User '{username}' has reached their quota limit ({user.quota}/{user.quota}). Task '{task.action}' on '{task.target}' skipped.")
            return False

        # 3. Resolve strategy
        strategy = self.strategies.get(task.action.lower())
        if not strategy:
            logger.error(f"Execution failed: Unsupported action strategy '{task.action}'.")
            return False

        # 4. Security Sandbox Verification
        if not self._is_path_safe(task.target):
            logger.warning(f"Security Alert: Blocked execution of '{task.action}' task. Target path '{task.target}' lies outside the sandbox directory '{self.sandbox_dir}'.")
            return False

        # 5. Reserve Quota (pessimistic reservation before async execution yields)
        user.increment_executed()

        # 6. Run Action Strategy
        logger.info(f"Initiating task '{task.action}' for user '{username}' on target '{task.target}'.")
        try:
            await strategy.execute(username, task.target, task.params)
            logger.info(f"Task completed successfully: {username}'s executed tasks count is now {user.executed_count}/{user.quota}.")
            return True
        except Exception as e:
            # Rollback reservation on failure
            user.decrement_executed()
            logger.error(f"Task failed during execution: {str(e)}")
            return False
