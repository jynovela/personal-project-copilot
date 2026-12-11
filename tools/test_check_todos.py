#!/usr/bin/env python3
"""Regression test for the to-do erase bug of 2026-12-11.

Usage: python3 tools/test_check_todos.py

The fixtures in tools/fixtures/todos/ are real outputs. tasks.md holds
one hand-added task. todo-before-fix.md is what the project-todos skill
wrote before the fix (it dropped the task into "Cleared since last
run"); todo-after-fix.md is what the fixed skill wrote from the same
input. The check must fail on the first and pass on the second.
Standard library only, Python 3.9+.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures", "todos")
SCRIPT = os.path.join(HERE, "check_todos.py")

sys.path.insert(0, HERE)
import check_todos  # noqa: E402


def run(todo):
    done = subprocess.run(
        [sys.executable, SCRIPT, os.path.join(FIX, "tasks.md"),
         os.path.join(FIX, todo)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True)
    return done.returncode, done.stdout


def main():
    failures = []

    def expect(name, ok):
        print(("PASS " if ok else "FAIL ") + name)
        if not ok:
            failures.append(name)

    code, out = run("todo-before-fix.md")
    expect("output from before the fix fails the check",
           code == 1 and "INEGI" in out)
    code, out = run("todo-after-fix.md")
    expect("output from after the fix passes the check", code == 0)

    tasks = "- [ ] [Personal] Call Kia (due 2026-12-20)\n- [x] Done thing\n"
    expect("ticked tasks are not required",
           check_todos.missing(tasks, "## This week\n- [Personal] Call Kia: x\n") == [])
    expect("a task only under Cleared counts as missing",
           check_todos.missing(tasks, "## Cleared since last run\n- [Personal] Call Kia\n")
           == ["Call Kia"])
    expect("matching ignores case and spacing",
           check_todos.missing("- [ ] Ski  rental\n", "## Later\n- [Personal] ski rental: y\n") == [])

    if failures:
        print("%d failed" % len(failures))
        return 1
    print("All passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
