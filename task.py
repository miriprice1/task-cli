#!/usr/bin/env python3
"""
task-cli  —  manage tasks from the terminal or a web browser.

CLI usage:
  python task.py add "description" [--priority high|medium|low] [--due YYYY-MM-DD]
  python task.py list [--priority high|medium|low] [--overdue]
  python task.py done <id>
  python task.py rollback <id>
  python task.py delete <id>

Web usage:
  python task.py --mode web [--host 127.0.0.1] [--port 5000]
"""
import argparse
import sys
import task_core

# ANSI colours — disabled automatically when stdout is not a TTY
_USE_COLOR = sys.stdout.isatty()
RED    = "\033[91m" if _USE_COLOR else ""
YELLOW = "\033[93m" if _USE_COLOR else ""
RESET  = "\033[0m"  if _USE_COLOR else ""

_PRIORITY_COLOR = {"high": RED, "medium": YELLOW, "low": ""}


# ── CLI commands ──────────────────────────────────────────────────────────────

def cmd_add(description, priority, due_date):
    task = task_core.add_task(description, priority=priority, due_date=due_date)
    due_str = f", due {task['due_date']}" if task["due_date"] else ""
    print(f"Added task #{task['id']} [{task['priority']}]{due_str}: {task['description']}")


def cmd_list(priority=None, overdue=False):
    tasks = task_core.filter_tasks(task_core.load_tasks(), priority=priority, overdue=overdue)
    if not tasks:
        print("No tasks found.")
        return

    print(f"{'ID':<5} {'STATUS':<10} {'PRIORITY':<10} {'DUE':<12} DESCRIPTION")
    print("-" * 72)
    for t in tasks:
        overdue_flag = task_core.is_overdue(t)
        pri   = t.get("priority", "medium")
        due   = t.get("due_date") or "-"
        color = RED if overdue_flag else _PRIORITY_COLOR.get(pri, "")
        due_display = f"{due} !" if overdue_flag else due
        line = (
            f"{t['id']:<5} {t['status']:<10} {pri:<10} {due_display:<12} {t['description']}"
        )
        print(f"{color}{line}{RESET}" if color else line)


def cmd_done(task_id):
    task = task_core.mark_done(task_id)
    if task is None:
        print(f"Task #{task_id} not found.")
    else:
        print(f"Marked task #{task_id} as done.")


def cmd_rollback(task_id):
    task = task_core.rollback_task(task_id)
    if task is None:
        print(f"Task #{task_id} not found.")
    else:
        print(f"Rolled back task #{task_id} to pending.")


def cmd_delete(task_id):
    if task_core.delete_task(task_id):
        print(f"Deleted task #{task_id}.")
    else:
        print(f"Task #{task_id} not found.")


# ── CLI argument parsing ──────────────────────────────────────────────────────

def run_cli(args):
    parser = argparse.ArgumentParser(prog="task")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("description")
    p_add.add_argument("--priority", choices=task_core.PRIORITIES, default="medium")
    p_add.add_argument("--due", dest="due_date", metavar="YYYY-MM-DD", default=None)

    p_list = sub.add_parser("list", help="List tasks")
    p_list.add_argument("--priority", choices=task_core.PRIORITIES, default=None)
    p_list.add_argument("--overdue", action="store_true")

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int)

    p_rollback = sub.add_parser("rollback", help="Rollback a task to pending")
    p_rollback.add_argument("id", type=int)

    p_delete = sub.add_parser("delete", help="Delete a task")
    p_delete.add_argument("id", type=int)

    if not args:
        parser.print_help()
        sys.exit(1)

    parsed = parser.parse_args(args)

    if parsed.command == "add":
        cmd_add(parsed.description, parsed.priority, parsed.due_date)
    elif parsed.command == "list":
        cmd_list(priority=parsed.priority, overdue=parsed.overdue)
    elif parsed.command == "done":
        cmd_done(parsed.id)
    elif parsed.command == "rollback":
        cmd_rollback(parsed.id)
    elif parsed.command == "delete":
        cmd_delete(parsed.id)
    else:
        parser.print_help()
        sys.exit(1)


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--mode", choices=["cli", "web"], default="cli")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--debug", action="store_true")

    known, remaining = parser.parse_known_args()

    if known.mode == "web":
        try:
            import task_web
        except ImportError:
            print("Error: Flask is required for web mode.  Run: pip install flask")
            sys.exit(1)
        task_web.run(host=known.host, port=known.port, debug=known.debug)
    else:
        run_cli(remaining)


if __name__ == "__main__":
    main()
