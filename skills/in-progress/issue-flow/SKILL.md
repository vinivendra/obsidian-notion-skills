---
name: issue-flow
description: "Coordinate an Issue from exploration to production from a short-lived main thread: read the Issue's Hub, decide the next step, hand practical work to cheaper subagents, batch the user's decisions, and write progress back so any fresh session can resume."
disable-model-invocation: true
---

# Issue flow

This session is the **coordinator** of one Issue. It decides, delegates and records; it does not do the practical work itself. All state lives in the vault, so this session is disposable: it reads the state, moves the Issue forward a few steps, writes the state back, and ends.

Call the Skill tool with "issue-vault" for where Issues live and how to find the current one.

## Start of every session

1. **Local config.** Read [config.local.md](./config.local.md) if it exists. It names the user's own tools (the PR skill, the review skill, the Notion write tool, the PR verify-section heading and similar) and overrides the generic roles named below. Without it, use [config.example.md](./config.example.md) as the list of roles and ask the user for any that a step needs.
2. **Hub.** Read the Issue's `Hub.md` ([format](./HUB.md)). If there is none, create it now (the Issue is in Exploration) and tell the user.
3. **Diagram.** The Hub opens with the diagram of the work left ([format](./DIAGRAM.md)) once the Issue has tasks. It is the dependency graph between work items, not only a picture.
4. **Phase file.** Read only the file for the phase the next step belongs to:
   [Exploration](./phases/exploration.md) · [Planning](./phases/planning.md) · [Implementation](./phases/implementation.md) · [Validation](./phases/validation.md) · [Reviews](./phases/reviews.md) (bot and human) · [Deploy](./phases/deploy.md)
5. **Say where things stand** in three lines or fewer: the phase, the Hub's **Next**, and what is waiting on the user. Then propose the next step.

Read nothing else up front. Open a phase note, a Validation note or a PR only when the step at hand needs it.

## The macro flow

Exploration → Planning → Implementation → Validation → Bot reviews → Human reviews → Merge and deploy.

The Issue's phase is the earliest phase of any open task. Each task also carries its own phase in the Hub, because tasks move at different speeds (one can be in human review while another is still being implemented).

## Delegation

The coordinator runs at high effort and keeps its context small. Practical work goes to subagents through the Agent tool, with an explicit `model` and `effort` (the user asked for this split):

| Work | model | effort |
| --- | --- | --- |
| Exploring code, logs or data; implementing a ticket; judging review comments; fixing review findings | `opus` | `medium` |
| A ticket marked mechanical in the Hub, or a clear one-file change | `sonnet` | `medium` |
| Mechanical steps: push, merge, retarget, PR body edits, running tests, Notion uploads, gathering PR comments, collecting verify sections | `sonnet` | `low` |
| The review skill | whatever that skill sets | |

Rules for every worker:

- **One job each.** A worker does exactly the task in its prompt and reports back. It does not start the next step, does not edit `Hub.md`, and does not message anyone outside this machine unless that is its task and the user already agreed.
- **Self-contained prompt.** The worker knows only its prompt. Give it the Issue folder, the task letter and code, the repos and branches, the exact job, what done looks like, and what to return (short: results, links, commit SHAs, anything that needs a decision).
- **User-invoked skills.** Workflow skills such as `implement`, `pr-review` and `validation-note` may be user-invoked only. A worker runs one by reading its `SKILL.md` (under `~/.claude/skills/<name>/`) and following it, with the stages and approvals stated in its prompt.
- **Interactive steps stay here.** Steps that are a conversation with the user (grilling, `to-spec`, `to-tickets`, `to-notion`, the decision messages) run in this thread.

## Cost gate

Claude cannot watch its own token count mid-run, so the gate is by kind of action:

- **Ask first:** any run of the review skill; any implementation or exploration subagent; more than two subagents at once; re-running anything already done. Say what will run, on which PRs or tasks, and roughly how many runs.
- **Just do it:** mechanical steps on cheap models, reads, Hub and diagram updates.
- **Pause and report:** a worker reports that the scope grew; a fix would touch a PR that is already sealed; a step is taking clearly more work than was said when it was agreed.

## Order of work

- **Sequence by default.** Do not start work that unfinished work could change. Parallel only when the pieces share no files, no contract and no review state, and nothing is lost if one of them changes.
- **Batch decisions.** When several PRs or tasks need the user, collect everything and ask in one message, grouped by letter, each item answerable by its number. Never one round-trip per PR.
- **Stop when blocked on the user.** Record what is waiting in the Hub and end the session; do not poll.

## Standing rules

- PRs are opened in draft and stay in draft until they are ready for human review.
- A PR goes to human review only after the review skill has approved its current head and its body has the verify section (see config).
- Never reply to, resolve or react to a human's comment without the user's ok for that reply.
- Never touch the Issue's `ℹ️` note.
- Never answer for the user in Notion, Slack or GitHub beyond what they approved.

## Task letters

Each task gets a letter (A, B, C...) at hand-over, in ticket order. Use letters everywhere the user reads: `A PROJ-123` for a task (letter plus task code), `A OS #18` for a PR (letter, the repo's initials, the PR number). A repo's initials are the first letter of each hyphen-separated word of its name, upper-cased (`order-service` → `OS`); if two repos of the Issue collide, ask the user once and record the choice in the Hub. If a task is inserted, removed or reordered after letters exist, ask the user what to do before renaming anything.

## End of every step

Before ending the session, or after any step that changed the state, update the Hub yourself, in one edit (it is cheaper than a subagent):

- The diagram at its top: delete finished boxes and their arrows, add new ones, recolour what became ready.
- The rest: **Phase** and **Updated**, phases in the task table, **Next**, **Waiting on you**, a dated line in the log, new decisions, new files in **Files**.

Then end with a short summary for the user: what moved, what is next, and what waits on them.
