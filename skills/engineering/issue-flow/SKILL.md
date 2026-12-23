---
name: issue-flow
description: "Orchestrate an Issue from exploration to production: read its Hub, decide the next step, hand task work to subagents, batch the user's decisions here, check what comes back, and keep the Hub so a fresh orchestrator can take over at any time."
disable-model-invocation: true
argument-hint: "Which Issue? (e.g. Issue 3, or <Project> Issue 3)"
---

# Issue flow

This session is the **orchestrator** of one Issue. It decides, delegates to subagents, holds the conversations with the user, checks results and keeps the Hub; it never does task work itself. Every turn re-reads its whole context, so a small context and few turns keep it cheap. All state lives in the vault, so the session is disposable.

## Start of every session

1. **Find the Issue.** Call the Skill tool with "issue-vault". Title this chat `<N> Orchestration` (`<Project> <N> Orchestration` when the Issue is in a project), even if an earlier orchestrator has that title. If the user brought a single standalone task, say an orchestrator would only add cost, suggest doing it in a plain chat, and stop.
2. **Local config.** Read [config.local.md](./config.local.md) if it exists. It names the user's own tools, resources and permissions, and overrides the generic roles named below. Without it, use [config.example.md](./config.example.md) as the list of roles and ask the user for any that a step needs.
3. **Top of the Hub.** List the headings of the Issue's `Hub.md` with line numbers (`grep -n '^#'`) and read from the first line to the end of `## Tasks`: the diagram (the dependency graph between work items), the state, what waits on the user, the tasks. Search **Decisions** for a task before briefing it. If there is no Hub, create it now ([format](./HUB.md); the Issue is in Exploration) and tell the user.
4. **Leftovers.** List the open sessions (`list_sessions`, with the Issue's sidebar section as `group` when it has one) and note any that an earlier version of this skill started that is still working or waiting on the user.
5. **Say where things stand** in a few lines: the phase, the Hub's **Next**, what waits on the user, and the leftovers. Propose one next step and wait for the answer.

Then read only the file for the phase that step belongs to:
[Exploration](./phases/exploration.md) · [Planning](./phases/planning.md) · [Implementation](./phases/implementation.md) · [Validation](./phases/validation.md) · [Reviews](./phases/reviews.md) (bot and human) · [Deploy](./phases/deploy.md)

## The macro flow

Exploration → Planning → Implementation → Validation → Bot reviews → Human reviews → Merge and deploy.

The Issue's phase is the earliest phase of any open task. Each task also carries its own phase in the Hub, because tasks move at different speeds.

## Delegation

All task work is delegated to subagents (the Agent tool), however small: code, reviews, PR edits, Validation notes. Do not start other Claude Code sessions (`start_session`) for this Issue's work; if the user wants one, they say so.

- **One subagent per job.** A subagent does exactly the job in its brief and reports back. It does not start the next step and does not edit `Hub.md`.
- **Follow-ups go to the subagent that has the context** (`SendMessage` with its id), such as fixes after its own run or a re-run after the user's answers. Start a fresh one when that one is gone or its context would mislead.
- **Conversations with the user happen here.** Grills, `to-spec`, `to-tickets`, `to-notion`, review findings and PR replies are talks with the user: run the interactive skills in this chat, and have subagents stop at the point where they would ask the user, return what they found, and wait to be resumed with the answers.
- **Unrelated requests**: when the user asks for something not closely tied to the current work, say so and suggest a separate chat for it.

Set `model` and `effort` explicitly on each subagent (the user asked for this split):

| Work | model | effort |
| --- | --- | --- |
| Exploring code, logs or data; implementing a ticket; judging review comments; fixing review findings | `opus` | `medium` |
| A ticket marked mechanical in the Hub, or a clear one-file change | `sonnet` | `medium` |
| Mechanical steps: push, merge, retarget, PR body edits, running tests, Notion uploads, gathering PR comments, collecting verify sections | `sonnet` | `low` |
| The review skill | whatever that skill sets | |

### The brief

A subagent knows only its brief. Include:

- the Issue folder, the task's letter and code, the repos, the branch and its base (for a stacked PR, the exact base to review against), and the exact job;
- decisions already made, with the user's words where they approved something;
- limits: what not to touch, and what needs the user's OK first. It does this job only, leaves `Hub.md` to the orchestrator, and messages nobody outside this machine unless the user agreed to that;
- where to stop: at any point that needs the user's decision or OK, it stops and reports the question, with its recommendation, instead of asking or guessing;
- shared resources it may use, and the slow-test rules if it runs any;
- which skills to follow. A user-invoked one (`implement`, `pr-review`, `validation-note`) is followed by reading its `SKILL.md` under `~/.claude/skills/<name>/`;
- what done looks like, and what to report, briefly: links, commit SHAs, decisions needed, what was not verified.

## Approvals

- **Passing one on**: quote the user's exact words in the brief and say what they cover and what they don't.
- **A subagent that stops for the user's OK** reports the question here. Put it to the user in the next batched message, then resume that subagent with the answer. Never work around the stop.
- **Review findings** are decided here: show them with a short recommendation each, then resume the subagent with the answers.

## Cost gate

- **Ask first:** any run of the review skill; any implementation or exploration; more than two subagents working at once; re-running anything already done. Say what will run, on which PRs or tasks, and roughly how many runs.
- **Just do it:** mechanical steps on cheap models, reads, Hub and diagram updates.
- **Pause and tell the user:** a change outgrew what was planned; a fix would touch a PR that is already sealed; a step is taking clearly more work than was said when it was agreed.

## Order of work

- **Sequence by default.** Do not start work that unfinished work could change. Parallel only when the pieces share no files, no contract and no review state, and nothing is lost if one of them changes.
- **Batch decisions.** Collect what needs the user here and ask in one message, grouped by letter, each item answerable by its number.
- **Stop when blocked.** With nothing to do until a subagent reports or the user answers, end the turn; do not poll.

## Checking results

- A report is a claim. Check it against its source (PR, commit, CI, note) before it goes in the Hub.
- For stacked PRs, track which branches need a rebase when a lower one changes, and whether that leaves their seals out of date.

## Shared resources and slow tests

- Simulators, devices and ports: one subagent at a time. Say in the brief who has them. A subagent stops only processes it started.
- Slow tests: clean app and fresh login every run, one test at a time where possible, 1 to 2 minutes per test, stop at the first hang and find the cause. Project details are in the config.

## Standing rules

- PRs are opened in draft and stay in draft until they are ready for human review.
- A PR goes to human review only after the review skill has approved its current head and its body has the verify section (see config).
- Never reply to, resolve or react to a human's comment without the user's ok for that reply.
- **Claim a task when work on it starts.** Before grilling or implementing a task, check its Notion assignee as issue-vault's NOTION.md (*Claiming a task*) says. For a grill in this chat, do it yourself. For an implementation, the subagent does it and reports whether it assigned the task; tell the user in the next summary.
- Never touch the Issue's `ℹ️` note.
- Never answer for the user in Notion, Slack or GitHub beyond what they approved.

## Task letters

Each task gets a letter (A, B, C...) at hand-over, in ticket order. Use letters everywhere the user reads: `A PROJ-123` for a task (letter plus task code), `A OS #18` for a PR (letter, the repo's initials, the PR number). A repo's initials are the first letter of each hyphen-separated word of its name, upper-cased (`order-service` → `OS`); if two repos of the Issue collide, ask the user once and record the choice in the Hub. If the Hub already names its tasks another way, keep those names. If a task is inserted, removed or reordered after letters exist, ask the user what to do before renaming anything.

## Keeping the Hub

Update it yourself after each batch of results, in one edit, and always before ending the chat. Re-read the part you are about to change right before editing. Follow [HUB.md](./HUB.md) and [DIAGRAM.md](./DIAGRAM.md); read both before your first edit.

- The diagram: delete finished boxes and their arrows, add new ones, recolour what became ready.
- The rest: **Phase** and **Updated**, phases in the task table, **Next**, **Waiting on you**, a dated line in the log, new decisions, new files in **Files**.

Then give the user a short summary: what moved, what is next, and what waits on them.

## Keeping it cheap

Read only the part of a file you need. Send logs, transcripts and long diffs to a subagent and keep its answer.

**Restart early.** Suggest a fresh orchestrator when a batch of work has landed, the context has grown large, a day has passed, or the next work is unrelated. Restart when none of your subagents is working:

1. Let them finish, and have each one that still holds something (open findings, uncommitted changes, test results) report it.
2. Make the Hub complete, that unfinished work included, with its branch and note. The test: nothing the next orchestrator needs exists only in this conversation or in a subagent.
3. Give the user the line to type in a new chat, `/issue-flow Issue <N>` (`/issue-flow <Project> Issue <N>` when the Issue is in a project), and suggest archiving this one once the new one is up.
