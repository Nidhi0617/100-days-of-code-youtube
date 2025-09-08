#!/usr/bin/env python3
"""
Simple TODO CLI

Commands:
  add <text>           Add a new task
  list                 List tasks
  done <id>            Mark a task as completed
  delete <id>          Delete a task

Data is stored in a JSON file in the user's home directory by default.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Optional, TypedDict


DEFAULT_DB_PATH = os.environ.get("TODO_DB", os.path.join(os.path.expanduser("~"), ".todo.json"))


class TaskDict(TypedDict):
    id: int
    text: str
    created_at: str
    completed: bool
    completed_at: Optional[str]


@dataclass
class Task:
    id: int
    text: str
    created_at: str
    completed: bool = False
    completed_at: Optional[str] = None

    @staticmethod
    def from_dict(data: TaskDict) -> "Task":
        return Task(
            id=data["id"],
            text=data["text"],
            created_at=data["created_at"],
            completed=data["completed"],
            completed_at=data.get("completed_at"),
        )

    def to_dict(self) -> TaskDict:
        return TaskDict(**asdict(self))


class TaskStore:
    def __init__(self, path: str = DEFAULT_DB_PATH) -> None:
        self.path = path
        self._ensure_file()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            self._write({"last_id": 0, "tasks": []})

    def _read(self) -> dict:
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            # Corrupt file, back it up and reset
            backup_path = self.path + ".bak"
            try:
                os.replace(self.path, backup_path)
            except OSError:
                pass
            data = {"last_id": 0, "tasks": []}
            self._write(data)
            return data

    def _write(self, data: dict) -> None:
        tmp_path = self.path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp_path, self.path)

    def list_tasks(self) -> List[Task]:
        data = self._read()
        return [Task.from_dict(t) for t in data.get("tasks", [])]

    def add_task(self, text: str) -> Task:
        data = self._read()
        new_id = data.get("last_id", 0) + 1
        now = datetime.utcnow().isoformat()
        task = Task(id=new_id, text=text, created_at=now)
        data["last_id"] = new_id
        data.setdefault("tasks", []).append(task.to_dict())
        self._write(data)
        return task

    def complete_task(self, task_id: int) -> Optional[Task]:
        data = self._read()
        tasks = data.get("tasks", [])
        for t in tasks:
            if t["id"] == task_id:
                if t.get("completed"):
                    break
                t["completed"] = True
                t["completed_at"] = datetime.utcnow().isoformat()
                self._write(data)
                return Task.from_dict(t)
        return None

    def delete_task(self, task_id: int) -> bool:
        data = self._read()
        tasks = data.get("tasks", [])
        new_tasks = [t for t in tasks if t["id"] != task_id]
        if len(new_tasks) == len(tasks):
            return False
        data["tasks"] = new_tasks
        self._write(data)
        return True


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simple TODO CLI")
    parser.add_argument("--db", dest="db", default=DEFAULT_DB_PATH, help="Path to JSON DB file")

    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("text", nargs=argparse.REMAINDER, help="Task description")

    sub.add_parser("list", help="List tasks")

    p_done = sub.add_parser("done", help="Mark a task as completed")
    p_done.add_argument("id", type=int, help="Task id")

    p_del = sub.add_parser("delete", help="Delete a task")
    p_del.add_argument("id", type=int, help="Task id")

    return parser


def cmd_add(store: TaskStore, text_parts: List[str]) -> int:
    if not text_parts:
        print("Error: no text provided. Usage: todo.py add <text>", file=sys.stderr)
        return 2
    text = " ".join(text_parts).strip()
    if not text:
        print("Error: empty text.", file=sys.stderr)
        return 2
    task = store.add_task(text)
    print(f"Added {task.id}: {task.text}")
    return 0


def cmd_list(store: TaskStore) -> int:
    tasks = store.list_tasks()
    if not tasks:
        print("No tasks.")
        return 0
    for t in tasks:
        status = "✓" if t.completed else " "
        print(f"{t.id:3d} [{status}] {t.text}")
    return 0


def cmd_done(store: TaskStore, task_id: int) -> int:
    task = store.complete_task(task_id)
    if not task:
        print(f"Task {task_id} not found or already completed.")
        return 1
    print(f"Completed {task.id}: {task.text}")
    return 0


def cmd_delete(store: TaskStore, task_id: int) -> int:
    ok = store.delete_task(task_id)
    if not ok:
        print(f"Task {task_id} not found.")
        return 1
    print(f"Deleted task {task_id}.")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = TaskStore(path=args.db)

    if args.command == "add":
        return cmd_add(store, args.text)
    if args.command == "list":
        return cmd_list(store)
    if args.command == "done":
        return cmd_done(store, args.id)
    if args.command == "delete":
        return cmd_delete(store, args.id)
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

