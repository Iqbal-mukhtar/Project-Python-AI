import asyncio
import logging
import os
from models import User, Task
from executor import TaskExecutor
from scheduler import AsyncScheduler

# Configure logging to console with a clean, readable format
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("TaskScheduler")

async def run_simulation() -> None:
    logger.info("=== STARTING SIMULATED STRATEGY-BASED SCHEDULER DEMO ===")
    
    # 1. Define Users with quota limits
    users_db = {
        "alice": User(username="alice", quota=2),  # Lower quota to easily trigger quota limitation
        "bob": User(username="bob", quota=5),
    }
    
    # 2. Get absolute path of sandbox directory for file references
    sandbox_dir = os.path.abspath(os.path.join(os.getcwd(), "sandbox"))
    logger.info(f"Initialized security sandbox path at: {sandbox_dir}")

    # Create dummy files inside sandbox to represent targets
    os.makedirs(sandbox_dir, exist_ok=True)
    with open(os.path.join(sandbox_dir, "data_sync.txt"), "w") as f:
        f.write("data to sync")
    with open(os.path.join(sandbox_dir, "data_backup.txt"), "w") as f:
        f.write("data to backup")
    with open(os.path.join(sandbox_dir, "temp_delete.txt"), "w") as f:
        f.write("temp data")

    # 3. Create Tasks list (with multiple tasks scheduled for the exact same time "12:00")
    tasks = [
        # Bob's tasks (Within quota, safe paths)
        Task(
            user="bob",
            time="12:00",
            action="sync",
            target=os.path.join(sandbox_dir, "data_sync.txt"),
            params={"mode": "full_mirror"},
        ),
        Task(
            user="bob",
            time="12:00",
            action="backup",
            target=os.path.join(sandbox_dir, "data_backup.txt"),
            params={"compression": "bzip2"},
        ),
        # Alice's tasks (Exceeds quota - Alice has quota=2 but we schedule 3 tasks)
        Task(
            user="alice",
            time="12:00",
            action="sync",
            target=os.path.join(sandbox_dir, "data_sync.txt"),
        ),
        Task(
            user="alice",
            time="12:00",
            action="delete",
            target=os.path.join(sandbox_dir, "temp_delete.txt"),
            params={"recursive": True},
        ),
        Task(
            user="alice",
            time="12:00",
            action="delete",
            target=os.path.join(sandbox_dir, "old_file.txt"),  # This will exceed Alice's quota (quota=2)
        ),
        # Security Violation Task (Path outside the sandbox)
        Task(
            user="bob",
            time="12:00",
            action="delete",
            target=os.path.abspath(os.path.join(os.getcwd(), "../unauthorized_file.txt")),
        ),
    ]

    # Initialize Executor and Scheduler
    executor = TaskExecutor(users_db=users_db, sandbox_dir=sandbox_dir)
    scheduler = AsyncScheduler(executor=executor, tasks=tasks)

    # 4. Trigger simulated tick for "12:00"
    logger.info("--- Simulating scheduler trigger at '12:00' ---")
    await scheduler.trigger_tasks_for_time("12:00")
    
    # Show final user quota status
    logger.info("--- Final Users Quota Status ---")
    for username, user in users_db.items():
        logger.info(f"User '{username}': Quota={user.quota}, Executed={user.executed_count}")
        
    logger.info("=== SIMULATION COMPLETED ===")

if __name__ == "__main__":
    asyncio.run(run_simulation())
