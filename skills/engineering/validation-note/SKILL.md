---
name: validation-note
description: Write or refresh the Validation note for one task of an Issue in the Obsidian vault, a reviewer-facing tour of everything the task's branches changed (PR links, Mermaid flow diagrams, file-by-file roles, the parts that need a human look) and a step-by-step validation checklist. Use after implementing or committing changes on a branch tied to an Issue's ticket or task, after addressing review feedback, when a Validation note's recorded commits no longer match the branch heads, or when the user asks to summarise, explain or document an implementation, or how to verify or test it.
---

# Validation note

One note per task, in the Issue's `Validation/` folder, that lets the user understand what the task's branches changed and check it by hand. It always describes the **accumulated** state of the branches, never a log of commits.

Call the Skill tool with "issue-vault" for where Issues live, how to find the current one, the `Validation/` naming rule, and how to tell whether the Issue is Notion-owned (then read the task from Notion, per its `NOTION.md`).

## Ask first

Before writing or rewriting the note, ask the user whether to update it, unless they already said yes to that in their latest message (for example by answering the combined question `implement` asks at the end). Say whether it is a new note or a refresh, and which commits it would now cover.

## 1. Gather

- **The task.** Find the ticket (vault-owned) or the Notion task (Notion-owned) this work belongs to: its number, its `PROJ-XXXX` ID if it has one, its title, what it asks for and its acceptance criteria.
- **The branches.** Every repo the task touched, from the Spec frontmatter (`repos`, `branch`) and the existing note's frontmatter. Repos are usually siblings of the current one (`~/Development/<repo>`); if one is not found, ask. For each repo, the diff is `git diff <merge-base>...HEAD` against the repo's default branch, and the commit list is `git log <merge-base>..HEAD`.
- **The PRs.** `gh pr list --head <branch> --state all` in each repo. A repo with no PR yet gets "no PR yet" in the table; never open one from this skill.
- **What needs attention.** Findings from `/code-review` and from the conversation (what was tricky, what was changed after review, what was left as a judgement call), and the PR review comments handled by `/pr-review`, with each one's verdict and the commit that addressed it. If this runs in a fresh session with none of that at hand, keep the existing note's items and add only what reading the diff shows; never invent review findings.
- **Earlier verification work.** Read `Exploration/Verification.md` before drafting the validation section: it holds verification notes taken while the problem was explored (environments, test data, traps, checks that already failed once). Skim the rest of `Exploration/` for setup that already works, such as a local harness or captured payloads, and reuse it instead of inventing a new one.
- **The existing note**, if any, with its scenarios exactly as they are, including the character inside each checkbox.

## 2. Write

Path: `Validation/<L> - PROJ-XXXX - <Short name>.md`, as `issue-vault` defines it (the task's letter from the Hub; the ticket number before hand-over). Write in English. The note is local, so links to `Exploration/` files and local paths are fine.

### Frontmatter

```yaml
---
task: PROJ-123
repos:
  - repo: library-api
    branch: feat/PROJ-123/overdue-reminders
    reflects: 73be177e
  - repo: notifications
    branch: feat/PROJ-123/overdue-reminder-email
    reflects: e75bf3a
---
```

`reflects` is the branch head the note describes. Any session can compare it with `git rev-parse HEAD` to tell whether the note is stale. Omit `task` while the task has no ID.

### Body

```markdown
```table-of-contents
title: 
maxLevel: 2
```
# <L> · PROJ-XXXX: <Short name>

Task: [<task title>](<Notion task URL>)

| Repo | Branch | PR |
| --- | --- | --- |
| <repo> | `<branch>` | [<L> <INITIALS> #123](<PR URL>) <PR title> |

## 1. What this task does
## 2. How it fits together
## 3. File by file
## 4. Needs a human look
## 5. How to validate
## 6. Not in this task        (optional)
## 7. How to verify in prod
```

The `table-of-contents` block (an Obsidian index of the `##` headings) goes right after the frontmatter in every note. Add it to older notes that lack it on their next refresh.

Leave out the task line until the task exists in Notion; add it on the first refresh after it does. PR references use the letter form from `issue-vault` (`A OS #18`); before hand-over, `#123` alone.

**1. What this task does.** One paragraph on the problem and the behaviour the task adds, then a short bullet list of the pieces it builds.

**2. How it fits together.** The macro view, as Mermaid diagrams, followed by a few sentences on the paths they show. Obsidian renders them in a narrow column, so keep them thin and top-down:

- `flowchart TD` or `sequenceDiagram`, never `LR`.
- At most about three nodes side by side. When a diagram grows wide, split it into several small ones, one per path or scenario.
- Short labels; break long ones with `<br/>`. Put payloads and parameters on edges only when they explain the flow.
- Show the existing parts the change plugs into (tables, queues, callers), not only the new code.

**3. File by file.** Grouped by repo, one table per repo: each changed file and its role, and how it relates to the others. Group by commit only when that really helps (for example, a release order that differs between commits); otherwise the reader should never need to know how the work was split into commits.

**4. Needs a human look.** One subsection per item: the parts that were tricky, what review found and how it was resolved, judgement calls, risks, and anything a reviewer should read closely. Each says where in the code it lives and why it matters. A PR review comment that led to a change, or that was answered without one on a judgement call, gets its own item with a link to the comment, its verdict and the commit (or the reason nothing changed).

**5. How to validate.** Built from the task's acceptance criteria and `Exploration/Verification.md`.

Every scenario is something the user actively does to check the task's behaviour: run a command, call an endpoint, use the app, read what the system wrote. Nothing else gets a scenario:

- Nothing passive or already checked by a machine: CI being green, PR checks passing, the suite or the linter passing, a deploy succeeding. Those go under *Already run by the agent*, or nowhere.
- Nothing about documentation, code comments, READMEs or changelogs. Changes to them are covered in *File by file* and, if they deserve a close read, in *Needs a human look*.
- No "read the code", "review the diff" or "read this test" scenarios; that is what *Needs a human look* is for.

A short list is fine. When little of the task can be checked by hand, write only the scenarios that can, even if that is one or two; never pad the list with reading tests or code. A task that changes no behaviour (only docs, comments, or a refactor the user can't observe) may have no scenarios at all; then say so in one line under the heading instead.

- **Setup:** the exact commands to bring up what the scenarios need (database, docker, local services, env vars, test data), in order. One fenced code block per terminal, holding every command that terminal runs, with short `#` comments where useful; never split one terminal's setup across several blocks. Say above each block what the terminal is for and whether it stays running.
- **Scenarios:** one checkbox per scenario, each with what to run or do, the exact parameters, and the expected result of every step. Put the commands in a fenced code block, one command per line with a blank line between steps, and a short trailing `#` comment where a step's purpose is not obvious. Keep inline code for names and values in the prose (files, fields, expected output), not for commands to run.

  ````markdown
  - [ ] **S1. A loan past its due date gets one reminder**
    - Run:
  ```shell
  ./scripts/seed.sh overdue-loan # One loan, due yesterday

  curl -s -X POST localhost:8080/jobs/reminders | jq

  curl -s -X POST localhost:8080/jobs/reminders | jq # Second run, same day
  ```
    - Expect: the first run answers `{"sent":1}`, the second `{"sent":0}`; the loan's `lastReminderAt` is today.
  ````

- **Long expected results.** A one-line `Expect:` is fine when the result is short. When there are many lines of expected text, lay them out so each can be checked at a glance, choosing per scenario whichever of these reads best:
  - A bullet list under `Expect:`, one expected result per bullet, when several separate things must hold (fields, rows, side effects).
  - A fenced code block under `Expect:` holding the expected output, when a single command prints many lines worth comparing as a whole.
  - A trailing `#` comment on each command in the scenario's code block, stating what that command should print or change, when every step has its own short result and keeping the result next to its command is clearest.

  All three are equally valid; pick by what the scenario needs, and mix them across scenarios of the same note.

- **Readable output.** Any command the user runs that prints JSON (API calls, CLI `--output json`, database queries) is piped to `jq` so it prints formatted, for example `curl -s localhost:8080/orders/42 | jq`. Where only part of the answer matters, filter to it (`| jq '.items[] | {id, status}'`) and say in the expected result what the filtered output looks like. Output in other structured formats gets the same treatment with a fitting tool (`column -t` for tables, `yq` for YAML). Payloads the command sends stay on one line when that keeps the command short, as long as what it prints is readable.
- **Prefer manual checks to automated tests.** The user validates by hand, so a scenario should exercise the behaviour directly (call the endpoint, run the job, read the database) rather than tell the user to run a test. When an automated test covers something, turn it into a manual check whenever that is reasonable: reproduce the test's setup and steps with the commands above and state what to look for. When a manual version is impossible (for example, the behaviour depends on a clock, a failure that can't be forced locally, or a service unreachable from the user's machine) or would take far more setup than it is worth, leave it out of the scenarios: never turn a test into a scenario to read. List the test under *Already run by the agent*, with a link and a few words on what it covers. Do not ask the user to run the suite either.
- **Already run by the agent:** a plain list (not checkboxes) of the automated checks already run, such as the test suite and typecheck, with their result and the commit they ran on.

The checkboxes belong to the user. They mark them with several characters (`[ ]`, `[x]`, `[-]`, `[/]` and others), each with its own meaning to them. Never tick, untick or remove a scenario. A scenario marked `[x]` is done and never changes, text or checkbox. On a refresh, decide for each existing scenario:

- **Still valid as written** (its code changed but the steps and expectations did not): leave it untouched and tell the user in the chat which ones to rerun and why.
- **Still valid, but its steps or expectations need to change** (slightly different results, commands adjusted to a new syntax, a renamed parameter): if it is not `[x]`, edit its text in place, keep its number and its checkbox character as they are, and mark it *(updated in `<sha>`)*. If it is `[x]`, leave it untouched and add the updated version as a new scenario with the next free number, unchecked (`[ ]`), marked *(new in `<sha>`)*.
- **No longer applies** (the behaviour it checks is gone or replaced): if it is not `[x]` (nor already `[-]`), cancel it by changing that one checkbox character to `-`, so it reads `[-]`, and change nothing else. If it is `[x]`, leave it untouched and tell the user in the chat that it was completed but no longer holds.

Then, for what the new commits add:

- New behaviour, or existing behaviour that changed significantly, gets new scenarios, numbered after the last existing one.
- A minor change (a small fix, a rename, a refactor, error-message wording, logging, docs or comments) gets no new scenario; at most it updates existing ones, as above.

**6. Not in this task.** What the task explicitly leaves to other tasks, when that would otherwise surprise a reviewer.

**7. How to verify in prod.** Always the last section. It is the runnable version of the PR's verify section (the section the PR body carries, whose heading `issue-flow`'s config names): what the user checks in production after the deploy. The PR body is the source of truth; when the section is not in the PR yet, draft it here and give the draft back to the caller to put in the PR body. Both must say the same thing: the note adds the commands and setup, never different checks.

- Open with one line naming the source PR(s), and what must already be in prod (other tasks' PRs) before the checks mean anything.
- **Setup (prod):** one fenced block per terminal, as in section 5: the profile or login, any helper function (for example one that runs a log query and prints rows as JSON), and the lookups for resource names. Read-only: never write to prod to test it. A name you cannot know (a log group in another account, a dashboard) gets a lookup command or a plain "pick it" line; never a guess presented as fact.
- **Scenarios:** unchecked checkboxes numbered `P1`, `P2`... (so they never collide with section 5's `S` numbers), each with what to run or look at and what to expect, in the same format as section 5. A check with no command (a dashboard, an analytics tool, an app store release) says where to look and what to compare.
- A check that only happens when something real occurs (an incident, a campaign) is still a scenario, marked *(only when <event> happens; don't force it)*.
- A task whose PR says it has no production effect gets one line saying so and why, and no scenarios.

### Refreshing

Rewrite the note from the current accumulated diff; do not append a section for the new commits. The exception is the scenarios in *How to validate* and *How to verify in prod*: existing ones are kept, updated or cancelled only as described above, never rewritten from scratch (the `P` scenarios follow the same `[x]` / `[-]` / *(updated in `<sha>`)* rules as the `S` ones).

On every refresh, also ask whether the new commits change what is true in production: a different log line or field, a renamed resource, a new dependency on another PR being deployed first, a new failure mode worth watching, a check that no longer applies. If so, update section 7 and tell the caller that the PR's verify section needs the same change; the two never drift apart. Keep any other text the user added by hand unless it is now wrong (then ask). Update `reflects` last.

## 3. Report

Say where the note is, whether it is new or refreshed, whether section 7 changed (and so the PR's verify section must change too, with the text to put there), which new scenarios were added, which existing scenarios should be rerun as written (and why), which were updated in place, which were cancelled with `[-]`, and which no longer apply or needed changes but were already `[x]`.
