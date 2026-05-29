import asyncio
import logging
from typing import List, Optional
from models import Task
from executor import TaskExecutor

logger = logging.getLogger("TaskScheduler")

class AsyncScheduler:
    """Schedules and executes tasks asynchronously when the target time is met."""

    def __init__(self, executor: TaskExecutor, tasks: List[Task]) -> None:
        self.executor = executor
        self.tasks = tasks

    async def trigger_tasks_for_time(self, time_str: str) -> None:
        """Finds tasks scheduled for the given time and executes them concurrently."""
        matching_tasks = [t for t in self.tasks if t.time == time_str]
        
        if not matching_tasks:
            return

        logger.info(f"Scheduler: Found {len(matching_tasks)} task(s) scheduled for '{time_str}'. Triggering concurrent execution...")
        
        # Run all matching tasks concurrently using asyncio.gather
        await asyncio.gather(
            *(self.executor.execute_task(task) for task in matching_tasks)
        )
        logger.info(f"Scheduler: Finished processing all tasks for '{time_str}'.")

    async def run_scheduler_loop(self, tick_interval_sec: float = 1.0) -> None:
        """Runs a real-time scheduler loop that checks the current time every tick."""
        import datetime
        logger.info("Scheduler loop started. Monitoring tasks...")
        
        last_checked_minute: Optional[str] = None
        
        try:
            while True:
                now = datetime.datetime.now()
                current_minute = now.strftime("%H:%M")
                
                # Execute only once per minute
                if current_minute != last_checked_minute:
                    last_checked_minute = current_minute
                    await self.trigger_tasks_for_time(current_minute)
                
                await asyncio.sleep(tick_interval_sec)
        except asyncio.CancelledError:
            logger.info("Scheduler loop stopped.")
