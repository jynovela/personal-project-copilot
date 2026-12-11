---
name: project-todos
description: Pull what the person has to do from each project's repos, tracker and status files, rank it by urgency, and rewrite todos/todo.md. Use when the person asks for their to-do list across projects, or when the daily scheduled run starts.
---

# project-todos

Builds one list of what the person has to do across their projects,
ranked by urgency. It reads the places listed in `todos/sources.md` and
rewrites `todos/todo.md` in full each run. Tasks the person adds by
hand live in `tasks.md`, and each run copies them in, so they stay on
the list until the person ticks them.

## Which items count

Every unticked line in `tasks.md` (`- [ ]`). The person added it, so it
always counts, and it stays until they tick it (`- [x]`) or delete the
line. Use the `[<project>]` tag on the line, or `[Personal]` when it has
none. Don't reword it.

Something only the person can do, found in a listed source:

- An open pull request that is not a draft. In a repo the person works
  in alone, every open pull request waits on them to review or merge.
- An open issue in a listed repo.
- A tracker issue in Triage, or one assigned to the person. Stories
  queued in Todo or Backlog for an agent to build are not to-dos. Give
  their count in one Later line per tracker instead. A test or
  throwaway issue is a Later line to delete it.
- A line in a status file that asks the owner for something: a blocker
  waiting on them, an answer they owe, a file or detail they haven't
  provided, a decision only they can make. In a post status file,
  `status: draft` with `asked_juan: yes` means a reply is owed.
- An open question in a listed questions file that names an action,
  such as a check to run or a choice to make.

Work an agent will do next on its own is not a to-do. Leave it out.

## Urgency

| Urgency | When |
| ------- | ---- |
| Now | Something is broken (a failing check on the main branch, an issue labeled red-main, bug or blocker), or it blocks other work from going on, or it is due within 2 days |
| This week | A pull request waiting on the person, an answer or file they owe that blocks a planned step, or due within 7 days |
| Later | Everything else: backlog to review, open questions with no deadline, nice-to-haves |

A `tasks.md` line goes in This week, unless its `(due <date>)` puts it
in Now, or the person moved it to another heading in `todo.md` by hand
(keep their choice). When two rules disagree, take the higher urgency. A status file can go
stale: if its own date is more than 7 days before today, cap its items
at This week and add `(status file from <date>)` to each line. If a
line doesn't say who has to act, add `(owner not named)`. Give each line one
short reason, taken from the source. Don't invent a due date.

## Steps

1. **Read the sources.** Run `date +%F`. Read `tasks.md` and
   `todos/sources.md`. For
   each repo, read open pull requests and open issues through the
   GitHub tools or `gh api`. For each status file, read the file from
   the repo's default branch. For each tracker, read open issues in the
   states above. If a source can't be read, note it and go on.
   **Output:** one line per source: read, or the error.
2. **Pick the to-dos.** Apply "Which items count" to what you read. Merge
   duplicates, such as a pull request and the issue it fixes. **Output:**
   the count per project.
3. **Rank.** Apply the urgency table. **Output:** the count per urgency.
4. **Compare.** If `todos/todo.md` exists, list the items in it that are
   no longer in any source. A `tasks.md` item counts as gone only when
   it is ticked or deleted there. **Output:** that list, or "None".
5. **Write `todos/todo.md`** in this shape, with today's date:

   ```text
   # To-do

   Updated <YYYY-MM-DD> from the sources in sources.md. Rewritten each run.

   ## Now
   - [<project>] <what to do>: <reason> (<link>)

   ## This week

   ## Later

   ## Cleared since last run
   - [<project>] <what it was>

   ## Couldn't read
   - <source>: <error>
   ```

   Write `None` under an empty heading. Every line has a link to the pull
   request, issue or file it comes from; a `tasks.md` item links to
   `tasks.md`. Keep each line to one sentence.
6. **Check.** Run `python3 tools/check_todos.py`. It fails when an
   unticked `tasks.md` line is missing from Now, This week or Later, or
   was reworded. Fix `todos/todo.md` until it passes. Never commit a
   list that fails it. **Output:** the check's last line.
7. **Commit.** `git add todos/todo.md` and commit as
   `project-todos | <n> now, <n> this week, <n> later`. Push only when
   the person or the scheduled run asked.
8. **Report:** open with the number of items per urgency and the Now
   items in full, then:

   ```text
   ## To-do report: <YYYY-MM-DD>
   ### Now
   ### Cleared since last run
   ### Couldn't read
   ```

## Never

- Change anything in a project's repo or tracker: no comments, no
  labels, no state changes. This skill only reads.
- Write to-dos onto wiki pages, or treat them as evidence about a
  product.
- Add an item that no source shows.
- Copy secrets, email addresses or phone numbers into the list.
