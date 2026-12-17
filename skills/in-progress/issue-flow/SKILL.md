---
name: issue-flow
description: "Orchestrate an Issue from exploration to production: read its Hub, decide the next step, delegate each task to a Claude Code session of its own, check what comes back, and keep the Hub so a fresh orchestrator can take over at any time."
disable-model-invocation: true
argument-hint: "Which Issue? (e.g. Issue 3)"
---

# Issue flow

This session is the **orchestrator** of one Issue. It decides, delegates, checks results and keeps the Hub; it never does task work itself. Every turn re-reads its whole context, so a small context and few turns keep it cheap. All state lives in the vault, so the session is disposable.

## Start of every session

1. **Find the Issue.** Call the Skill tool with "issue-vault". Title this chat `<N> Orchestration`, even if an earlier orchestrator has that title. If the user brought a single standalone task, say an orchestrator would only add cost, suggest a plain session for it, and stop.
2. **Local config.** Read [config.local.md](./config.local.md) if it exists. It names the user's own tools, resources and permissions, and overrides the generic roles named below. Without it, use [config.example.md](./config.example.md) as the list of roles and ask the user for any that a step needs.
3. **Top of the Hub.** List the headings of the Issue's `Hub.md` with line numbers (`grep -n '^#'`) and read from the first line to the end of `## Tasks`: the diagram (the dependency graph between work items), the state, what waits on the user, the tasks. Search **Decisions** for a task before briefing it. If there is no Hub, create it now ([format](./HUB.md); the Issue is in Exploration) and tell the user.
4. **Leftovers.** List the open sessions (`list_sessions`, with the Issue's sidebar section as `group` when it has one). Note a previous orchestrator, and any of its sessions still working or waiting on the user.
5. **Say where things stand** in a few lines: the phase, the Hub's **Next**, what waits on the user, and the leftovers. If a previous orchestrator is still open, ask the user to archive it or stop using it, since two would both edit the Hub. Propose one next step and wait for the answer.

Then read only the file for the phase that step belongs to:
[Exploration](./phases/exploration.md) · [Planning](./phases/planning.md) · [Implementation](./phases/implementation.md) · [Validation](./phases/validation.md) · [Reviews](./phases/reviews.md) (bot and human) · [Deploy](./phases/deploy.md)

## The macro flow

Exploration → Planning → Implementation → Validation → Bot reviews → Human reviews → Merge and deploy.

The Issue's phase is the earliest phase of any open task. Each task also carries its own phase in the Hub, because tasks move at different speeds.

## Delegation

All task work is delegated, however small: code, reviews, PR edits, Validation notes.

- **Session** (`start_session`): anything that ends in a PR, needs the user's decisions, or will have follow-ups. Grills, specs, implementation and reviews are sessions, and their conversations with the user happen there.
- **Subagent** (Agent tool): a short job with a clear answer and nothing for the user to decide, such as checking a PR against its brief, gathering comments or a code lookup.
- **One session per task or per PR**, whichever fits. A follow-up goes to the session of yours that already has the context.
- **Unrelated requests**: when the user asks for something not closely tied to the current work, suggest a new session for it and let them choose.

Without the desktop app's session tools, use subagents for everything and hold the conversations with the user here.

Set `model` and `effort` explicitly on both (the user asked for this split):

| Work | model | effort |
| --- | --- | --- |
| Exploring code, logs or data; grills and specs; implementing a ticket; judging review comments; fixing review findings | `opus` | `medium` |
| A ticket marked mechanical in the Hub, or a clear one-file change | `sonnet` | `medium` |
| Mechanical steps: push, merge, retarget, PR body edits, running tests, Notion uploads, gathering PR comments, collecting verify sections | `sonnet` | `low` |
| The review skill | whatever that skill sets | |

### The brief

A session or subagent knows only its brief. Include:

- the Issue folder, the task's letter and code, the repos, the branch and its base (for a stacked PR, the exact base to review against), and the exact job;
- decisions already made, with the user's words where they approved something;
- limits: what not to touch, and what needs the user's OK first. It does this job only, leaves `Hub.md` to the orchestrator, and messages nobody outside this machine unless the user agreed to that;
- shared resources it may use, and the slow-test rules if it runs any;
- which skills to follow. A user-invoked one (`implement`, `pr-review`, `to-spec`) is followed by reading its `SKILL.md` under `~/.claude/skills/<name>/`;
- what done looks like, and what to report, briefly: links, commit SHAs, decisions needed, what was not verified;
- for a session: "Use subagents for wide reading, to keep your own context small. Wait for background work within the same turn where you can. Report only a result, a question or a blocker, never that something is still running."

### Sessions belong to their orchestrator

Work only with the sessions you started. A new orchestrator starts new ones, even for a task an earlier orchestrator's session worked on, and briefs them from the Hub, the PR and the notes. Reuse an earlier session only when the user explicitly says so; it reports to the orchestrator that started it, so ask it to send you its result with `SendMessage`, and set `notify_when_idle`.

Before starting a session on a branch or PR that an earlier session is still working on, tell the user and wait until that one has finished or been stopped.

## Approvals

- **Passing one on**: quote the user's exact words and say what they cover and what they don't.
- **If the session still wants the user's own OK**, link the session and give the user a reply to paste there. The step stays with that session: never work around it or do it here.
- **Review findings** are decided in the task's session. Add a short recommendation when you point the user there.

## Cost gate

- **Ask first:** any run of the review skill; any implementation or exploration; more than two sessions or subagents working at once; re-running anything already done. Say what will run, on which PRs or tasks, and roughly how many runs. A re-run on a PR already in review is asked by the task's session.
- **Just do it:** mechanical steps on cheap models, reads, Hub and diagram updates.
- **Pause and tell the user:** a change outgrew what was planned; a fix would touch a PR that is already sealed; a step is taking clearly more work than was said when it was agreed.

## Order of work

- **Sequence by default.** Do not start work that unfinished work could change. Parallel only when the pieces share no files, no contract and no review state, and nothing is lost if one of them changes.
- **Batch decisions.** Collect what needs the user here and ask in one message, grouped by letter, each item answerable by its number.
- **Stop when blocked.** With nothing to do until a session reports or the user answers, end the turn; do not poll.

## Checking results

- A report is a claim. Check it against its source (PR, commit, CI, note) before it goes in the Hub.
- For stacked PRs, track which branches need a rebase when a lower one changes, and whether that leaves their seals out of date.

## Shared resources and slow tests

- Simulators, devices and ports: one session at a time. Say in the brief who has them. A session stops only processes it started.
- Slow tests: clean app and fresh login every run, one test at a time where possible, 1 to 2 minutes per test, stop at the first hang and find the cause. Project details are in the config.

## Standing rules

- PRs are opened in draft and stay in draft until they are ready for human review.
- A PR goes to human review only after the review skill has approved its current head and its body has the verify section (see config).
- Never reply to, resolve or react to a human's comment without the user's ok for that reply.
- Never touch the Issue's `ℹ️` note.
- Never answer for the user in Notion, Slack or GitHub beyond what they approved.

## Task letters

Each task gets a letter (A, B, C...) at hand-over, in ticket order. Use letters everywhere the user reads: `A PROJ-123` for a task (letter plus task code), `A OS #18` for a PR (letter, the repo's initials, the PR number). A repo's initials are the first letter of each hyphen-separated word of its name, upper-cased (`order-service` → `OS`); if two repos of the Issue collide, ask the user once and record the choice in the Hub. If the Hub already names its tasks another way, keep those names. If a task is inserted, removed or reordered after letters exist, ask the user what to do before renaming anything.

## Keeping the Hub

Update it yourself after each batch of results, in one edit, and always before ending the session. Re-read the part you are about to change right before editing. Follow [HUB.md](./HUB.md) and [DIAGRAM.md](./DIAGRAM.md); read both before your first edit.

- The diagram: delete finished boxes and their arrows, add new ones, recolour what became ready.
- The rest: **Phase** and **Updated**, phases in the task table, **Next**, **Waiting on you**, a dated line in the log, new decisions, new files in **Files**.

Then give the user a short summary: what moved, what is next, and what waits on them.

## Keeping it cheap

Read only the part of a file you need. Send logs, transcripts and long diffs to a subagent and keep its answer.

**Restart early.** Suggest a fresh orchestrator when a batch of work has landed, the context has grown large, a day has passed, or the next work is unrelated. Restart when none of your sessions is working:

1. Let them finish, and have each one that still holds something (open findings, uncommitted changes, test results) report it.
2. Make the Hub complete, that unfinished work included, with its branch and note. The test: nothing the next orchestrator needs exists only in this conversation or in a session.
3. Give the user the line to type in a new session, `/issue-flow Issue <N>`, and suggest archiving this session and its sessions once the new one is up.
