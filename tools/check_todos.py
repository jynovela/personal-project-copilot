#!/usr/bin/env python3
"""Check that every open hand-added task is still on the to-do list.

Usage:
    python3 tools/check_todos.py                      # tasks.md vs todos/todo.md
    python3 tools/check_todos.py TASKS_FILE TODO_FILE

Each unticked line in tasks.md (`- [ ] ...`) is a task the person added
by hand. The daily project-todos run rewrites todos/todo.md in full, so
this check makes sure no such task fell off. A task counts as present
when its text, without the `[Project]` tag and `(due ...)` note, appears
in a list line of todo.md above "Cleared since last run".

Exits 1 and names each missing task when any is missing. Standard
library only, Python 3.9+.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPEN_TASK = re.compile(r"^\s*-\s*\[ \]\s*(.+?)\s*$")
TAG = re.compile(r"^\[[^\]]+\]\s*")
DUE = re.compile(r"\s*\(due [^)]*\)\s*$", re.IGNORECASE)


def norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def open_tasks(text):
    """Return the text of every unticked task line, tag and due date removed."""
    tasks = []
    for line in text.splitlines():
        match = OPEN_TASK.match(line)
        if match:
            tasks.append(DUE.sub("", TAG.sub("", match.group(1))).strip())
    return tasks


def listed_lines(text):
    """Return the list lines of todo.md that are still to do, normalized."""
    lines = []
    for line in text.splitlines():
        if line.startswith("## ") and "cleared" in line.lower():
            break
        if line.lstrip().startswith("- "):
            lines.append(norm(line))
    return lines


def missing(tasks_text, todo_text):
    lines = listed_lines(todo_text)
    return [t for t in open_tasks(tasks_text)
            if not any(norm(t) in line for line in lines)]


def main(argv):
    if len(argv) == 3:
        tasks_path, todo_path = argv[1], argv[2]
    elif len(argv) == 1:
        tasks_path = os.path.join(ROOT, "tasks.md")
        todo_path = os.path.join(ROOT, "todos", "todo.md")
    else:
        print(__doc__)
        return 2
    if not os.path.exists(tasks_path):
        print("OK: no tasks.md, so no hand-added tasks to keep.")
        return 0
    with open(tasks_path, encoding="utf-8") as f:
        tasks_text = f.read()
    todo_text = ""
    if os.path.exists(todo_path):
        with open(todo_path, encoding="utf-8") as f:
            todo_text = f.read()
    gone = missing(tasks_text, todo_text)
    for task in gone:
        print("ERROR: open task in tasks.md is not on the to-do list: " + task)
    if gone:
        return 1
    print("OK: all %d open hand-added tasks are on the to-do list."
          % len(open_tasks(tasks_text)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
