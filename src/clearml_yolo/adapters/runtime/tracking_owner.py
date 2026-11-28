"""Identify the task-owning invocation and its native workers."""

import os

OWNER_PID_ENV = "CY_CLEARML_OWNER_PID"
OWNER_TASK_ENV = "CY_CLEARML_OWNER_TASK_ID"


def is_tracking_worker() -> bool:
    owner_pid = os.environ.get(OWNER_PID_ENV)
    if owner_pid and os.environ.get(OWNER_TASK_ENV) and owner_pid != str(os.getpid()):
        return True
    local_rank = os.environ.get("LOCAL_RANK")
    if local_rank is not None and local_rank != "-1" and not (owner_pid and os.environ.get(OWNER_TASK_ENV)):
        raise ValueError("Top-level LOCAL_RANK launches are unsupported; invoke the cy command directly")
    return False
