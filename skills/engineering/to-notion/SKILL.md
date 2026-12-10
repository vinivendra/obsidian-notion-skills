---
name: to-notion
description: "Copy the Issue's Tickets into the Notion Story as self-contained tasks, add a Solução técnica summary to the Story, and mark Spec.md and the ticket files as out of date. From then on Notion is the source of truth."
disable-model-invocation: true
---

# To Notion

Hand an Issue over to Notion: every ticket becomes a task linked to the Story, the Story gets a short `Solução técnica` section, and the local `Spec.md` and ticket files are marked out of date. After this, the Spec and Tickets are edited only in Notion.

Call the Skill tool with "issue-vault" for where Issues live and how to find the current one. Then read its `NOTION.md` for the Notion side: the language rule, the Story, the task format, the `Solução técnica` format and the out-of-date banner. Follow it exactly; this skill only orders the steps.

## Process

### 1. Gather

Find the current Issue. Read its `Spec.md`, every file in `Tickets/`, and the `ℹ️` note.

- If the Issue is already Notion-owned (the banner is there), stop. Tell the user, and point them at `/to-spec` or `/to-tickets`, which edit Notion directly.
- If there is no `Spec.md` or no tickets, stop and say which `/to-spec` or `/to-tickets` run is missing.
- Get the Story link from the `ℹ️` note. If it is not there, ask the user for it.

Fetch the Story, its tasks relation, the Tasks data source schema and every task already linked. If tasks are already linked, show them and ask whether they correspond to some of these tickets (to be updated instead of created) or are unrelated (to be left alone). Never create a duplicate of a task that exists.

### 2. Draft

Draft everything in Portuguese before writing anything.

- **One task per ticket**, in the ticket's number order, which is already dependency order. Translate the ticket and make it self-contained: go through the Spec and pull into each task every decision, rule, constraint, payload, test approach and out-of-scope note the implementer of that task needs. A task that only makes sense next to the Spec is not done.
- **The `Solução técnica` section**, condensed from the Spec and the tickets.

- **A letter per task** (A, B, C...), in ticket order. If the Hub already has letters (some tasks were handed over earlier), continue from the last one; if a new ticket belongs between existing ones, ask the user whether to renumber or append.

Keep each ticket's status: a ticket already `in-progress` or `done` is created with the matching Status option from the schema, not the default, and its ticked criteria stay ticked.

### 3. Approve

Show the user, in this order:

1. The task list: letter, title, labels, status, blocked by, and for each task the context you pulled in from the Spec (one line per item), so they can see nothing was lost.
2. The full `Solução técnica` text, or a diff against the existing section.

Iterate until they approve. Offer to show any full task body before writing.

### 4. Write to Notion

1. Create the tasks in order, so each task's blockers already exist when it mentions them. Link each one to the Story through the relation.
2. Add `## Solução técnica` at the end of the Story, mentioning the new tasks.
3. Fetch the Story and each task again. Check that the relation lists every task, every mention resolves, and nothing else on the Story changed.

If a write fails halfway, stop and tell the user what exists in Notion and what does not. Do not mark local files out of date until every write has succeeded.

### 5. Mark the local files out of date

Add the banner from `NOTION.md` as the first line of the body of `Spec.md` and of every ticket file, with today's date. Ticket banners link their own task as well as the Story. Change nothing else in those files.

Do not touch `Exploration/` or the `ℹ️` note; `Grilling.md` and the Exploration files stay valid.

### 6. Fill the Hub's task table

Add one row per task to the task table in the Issue's `Hub.md`: letter, short name, the task's ID from Notion, and phase (`Implementation`, or the phase matching its status). Leave PRs and "Waiting on" empty. If there is no `Hub.md`, create it with just the **Phase** and **Updated** line, the task table and a **Next** line, following the `issue-flow` skill's `HUB.md`. Change nothing else in the Hub.

### 7. Report

List the tasks created (letter, title and link) and the Story link, and remind the user that future changes go through `/to-spec` or `/to-tickets`, which now write to Notion.
