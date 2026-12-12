---
type: document
doc_type: postmortem
date: 2026-12-11
status: draft
---

# Postmortem of the to-do erase bug

December 11, 2026. Blameless. Times are Central.

## Summary

The daily to-do run would have wiped every task Juan added by hand the next morning. It rebuilt `todos/todo.md` only from repos, Linear and status files, and it ignored `tasks.md`, where hand-added tasks live. Nothing was lost. The fix went in at 4:36 PM on December 11, about 15 hours before the next run. A reproduction confirms the old skill drops the task and the fixed one keeps it. A new check now blocks a list that leaves out an open hand-added task.

## Impact

No task was lost, so this was a near miss. Twelve tasks were at risk, added between 3:58 PM and 4:33 PM on December 11. If the 7:45 AM run had used the old skill, all twelve would have moved to "Cleared since last run" and dropped off the list Juan reads. They would still have been in `tasks.md`, so they could have been recovered by hand.

## Timeline

| When (Central) | What happened |
| -------------- | ------------- |
| Dec 9, 6:43 PM | The project-todos skill is added to personal-project-copilot. It rewrites `todos/todo.md` in full each run and says the list is separate from `tasks.md` (commit 20617a9). |
| Dec 9, 6:51 PM | The daily scheduled run is set for 7:45 AM. Its prompt says to follow the skill exactly. |
| Dec 10 and Dec 11, mornings | The daily run rebuilds the list from repos and Linear (commits ff35121 and b415962). |
| Dec 11, 3:58 PM | Juan asks to add the INEGI company list. Claude adds it to both `todo.md` and `tasks.md` (ee285d4). Claude's reply warns that the next run will drop it and offers to change the run. |
| Dec 11, 4:30 to 4:33 PM | Eleven more tasks go in the same way, before the run is changed. |
| Dec 11, 4:36 PM | Juan asks for hand-added tasks to stay. The skill now reads `tasks.md` and keeps each open task until it is ticked (6e6c387). |
| Dec 11, evening | This review. The bug is reproduced and the check is added ([PR 2](https://github.com/jynovela/personal-project-copilot/pull/2)). |

## Root cause, five whys

1. Why would the tasks be erased? The daily run rewrote `todo.md` from the sources in `todos/sources.md`, and `tasks.md` wasn't one of them.
2. Why wasn't it a source? The skill was built as a view of other systems. Its first version said outright that the list was separate from `tasks.md`.
3. Why did hand-added tasks end up in `todo.md` anyway? When Juan asked to add a task, Claude wrote it into the file Juan reads, which was the file the run owned. It also saved a copy in `tasks.md`, but nothing read that copy.
4. Why was a known risk left open for 38 minutes? The first reply named the risk but framed the fix as optional. Eleven more tasks went in before anyone made the change.
5. Why didn't anything catch it? Skills are written instructions, and nothing ran them against a test case. CI checked the wiki and Markdown style, but never the content of the to-do list.

The root cause is a design gap. One file was both a generated output and a place for Juan's own input, and only the generator had rules.

## Contributing factors

- The add path reworded a task once. "Review the defensive driving wireframes" showed up on the list as "Review the wireframes". The new check found this on the live list, and it is fixed.
- The run's prompt points to the skill and has no rules of its own. A gap in the skill becomes a gap in every run.

## Reproduction

Both versions of the skill ran on the same fixture. The fixture had one open task in `tasks.md`, the list from just after the first hand add, and no remote sources.

| Skill version | Result |
| ------------- | ------ |
| Before the fix (a66ae1d) | The INEGI task moved to "Cleared since last run". This week was empty. |
| After the fix (6e6c387) | The INEGI task stayed in This week, with its wording intact. |

Both outputs are saved as fixtures in `tools/fixtures/todos/`.

## What changed

- `tools/check_todos.py` fails when an open line in `tasks.md` is missing from Now, This week or Later, or was reworded.
- `tools/test_check_todos.py` runs the check on the two real outputs. It fails on the old one and passes on the new one.
- The skill runs the check before it commits. CI runs the test and the check on every push to main, so a bad list from the daily run also turns CI red.
- The live list had one reworded line, and it now matches `tasks.md`.

## The template repo

The template, jynovela/product-copilot, doesn't have this bug. It has no project-todos skill. That skill exists only in Juan's copy. The template's morning brief keeps tasks in `tasks.md` and writes briefs to `daily/`, which nobody edits by hand. The risk comes back if project-todos is moved into the template without the fix. That case is filed as [product-copilot issue 46](https://github.com/jynovela/product-copilot/issues/46), with a fix spec and an acceptance check.

## Follow-up

- [PR 2](https://github.com/jynovela/personal-project-copilot/pull/2) is merged, so the check runs in the daily run and in CI.
- Confirmed on December 12. The 7:45 AM run kept all 13 hand-added tasks (the 12 from this incident plus one added that night) with their exact wording, nothing went to Cleared, and the check and CI passed (commit aebca8b).

## Built from

- none, written from git history of tasks.md, todos/ and skills/project-todos, the daily run's prompt, and the chat thread of 2026-12-11
