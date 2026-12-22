"""Command-line task manager that stores tasks in a JSON file."""

import argparse
import json
import os
import sys
from datetime import date, datetime
from pathlib import Path

DEFAULT_FILE = Path.home() / ".tasks.json"


def parse_date(text):
    """Turn YYYY-MM-DD into a date string, or raise an argparse error."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid date '{text}', use YYYY-MM-DD")


def load_tasks(path):
    """Return saved tasks. A missing file means there are no tasks yet."""
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_tasks(path, tasks):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=4, ensure_ascii=False)


def add_task(tasks, title, due=None):
    title = title.strip()
    if not title:
        raise ValueError("title cannot be empty")
    next_id = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": next_id, "title": title, "due": due, "status": "todo"}
    tasks.append(task)
    return task


def find_task(tasks, task_id):
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise ValueError(f"no task with id {task_id}")


def filter_tasks(tasks, status=None, due_before=None, overdue=False, today=None):
    """Filter by status, by due date (on or before), or by overdue."""
    today = today or date.today().isoformat()
    result = tasks
    if status:
        result = [t for t in result if t["status"] == status]
    if due_before:
        result = [t for t in result if t["due"] and t["due"] <= due_before]
    if overdue:
        result = [t for t in result
                  if t["status"] == "todo" and t["due"] and t["due"] < today]
    return result


def build_parser():
    parser = argparse.ArgumentParser(prog="tasks", description="Manage your tasks.")
    parser.add_argument("--file", default=os.environ.get("TASKS_FILE", DEFAULT_FILE),
                        help="JSON file to store tasks in")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="add a task")
    add.add_argument("title")
    add.add_argument("--due", type=parse_date, help="due date, YYYY-MM-DD")

    show = commands.add_parser("list", help="list tasks")
    show.add_argument("--status", choices=["todo", "done"])
    show.add_argument("--due-before", type=parse_date, help="due on or before this date")
    show.add_argument("--overdue", action="store_true", help="unfinished and past due")

    for name, text in (("done", "mark a task as done"), ("delete", "delete a task")):
        command = commands.add_parser(name, help=text)
        command.add_argument("id", type=int)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        tasks = load_tasks(args.file)
        if args.command == "add":
            task = add_task(tasks, args.title, args.due)
            save_tasks(args.file, tasks)
            print(f"Added task {task['id']}: {task['title']}")
        elif args.command == "list":
            found = filter_tasks(tasks, args.status, args.due_before, args.overdue)
            if not found:
                print("No tasks found.")
            for t in found:
                print(f"{t['id']:>3}  [{t['status']}]  {t['due'] or 'no date':<10}  {t['title']}")
        else:
            task = find_task(tasks, args.id)
            if args.command == "done":
                task["status"] = "done"
            else:
                tasks.remove(task)
            save_tasks(args.file, tasks)
            print(f"{'Completed' if args.command == 'done' else 'Deleted'} task {args.id}.")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
