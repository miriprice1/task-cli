"""Shared task data operations used by both CLI and web interfaces."""
import json
import os
from datetime import date, datetime

TASKS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")
PRIORITIES = ("high", "medium", "low")


def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r") as f:
        return json.load(f)


def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def _next_id(tasks):
    return max((t["id"] for t in tasks), default=0) + 1


def is_overdue(task):
    due = task.get("due_date")
    return bool(due and task["status"] != "done" and due < date.today().isoformat())


def filter_tasks(tasks, priority=None, overdue=False):
    result = tasks
    if priority:
        result = [t for t in result if t.get("priority", "medium") == priority]
    if overdue:
        result = [t for t in result if is_overdue(t)]
    return result


def add_task(description, priority="medium", due_date=None):
    tasks = load_tasks()
    task = {
        "id": _next_id(tasks),
        "description": description,
        "status": "pending",
        "priority": priority,
        "due_date": due_date,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    tasks.append(task)
    save_tasks(tasks)
    return task


def mark_done(task_id):
    """Returns the updated task, or None if not found."""
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["status"] = "done"
            save_tasks(tasks)
            return t
    return None


def rollback_task(task_id):
    """Set a done task back to pending. Returns the task, or None if not found."""
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["status"] = "pending"
            save_tasks(tasks)
            return t
    return None


def delete_task(task_id):
    """Returns True if deleted, False if not found."""
    tasks = load_tasks()
    new_tasks = [t for t in tasks if t["id"] != task_id]
    if len(new_tasks) == len(tasks):
        return False
    save_tasks(new_tasks)
    return True
