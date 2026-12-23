---
name: to-tickets
description: Break the Issue's Spec.md, a plan, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, written one file per ticket into the Issue's Tickets folder in the Obsidian vault, or as tasks on the Notion Story once the Issue is in Notion.
disable-model-invocation: true
---

# To Tickets

Break a plan, spec, or conversation into a set of **tickets**: tracer-bullet vertical slices, each declaring the tickets that **block** it.

Call the Skill tool with "issue-vault" for where Issues live, how to find the current one, and the rules for writing Tickets.

## If the Issue is already in Notion

If issue-vault says the Issue is Notion-owned, the Tickets are the Story's tasks in Notion and the local `Tickets/` folder is frozen: never edit it or add files to it. Follow issue-vault's `NOTION.md`. Run the process below with these changes:

- **Gather** from the Story (including `Solução técnica`) and its tasks instead of `Spec.md` and `Tickets/`, plus the conversation and any new Exploration notes.
- **Quiz** on the change, not the whole breakdown: tasks to add, tasks whose content or blockers change, tasks to drop. Leave tasks that are `In progress` or later alone unless the user says otherwise, and never delete a task: propose moving it out of scope and let the user decide.
- **Write** to Notion in Portuguese, in the task format from `NOTION.md`: create new tasks blockers first, update changed ones in place, and update the `Solução técnica` mentions and `Ordem` bullet to match.

## Process

### 1. Gather context

Find the current Issue and read its `Spec.md`: that is the default source. If the user passes a different reference (a path or a URL) as an argument, read that instead. With no Spec, work from whatever is already in the conversation context.

Read the Issue's `ℹ️` note too, and look for two sections (issue-vault describes them):

- **`Tickets`**: the user's notes for this skill. Follow them when slicing and writing the tickets.
- **`To do`**: before drafting the breakdown, list every open item that the tickets depend on (a decision not yet made, a fact not yet confirmed) and remind the user of them. Ask whether to go ahead anyway. Do not put an unresolved item into a ticket on your own: ask the user, item by item, whether it should be carried into the ticket it affects. Write the ones they approve in plain words, not as a pointer to the note. Leave unrelated items out, and never tick or edit the list yourself.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Ticket titles and descriptions should use the project's domain glossary vocabulary, and respect ADRs in the area you're touching.

Look for opportunities to prefactor the code to make the implementation easier. "Make the change easy, then make the easy change."

### 3. Draft vertical slices

Break the work into **tracer bullet** tickets.

<vertical-slice-rules>

- Each slice cuts a narrow but COMPLETE path through every layer (schema, API, UI, tests): vertical, NOT a horizontal slice of one layer
- A completed slice is demoable or verifiable on its own
- Each slice is sized to fit in a single fresh context window
- Any prefactoring should be done first

</vertical-slice-rules>

Give each ticket its **blocking edges**: the other tickets that must complete before it can start. A ticket with no blockers can start immediately.

**Wide refactors are the exception to vertical slicing.** A **wide refactor** is one mechanical change (rename a column, retype a shared symbol) whose **blast radius** fans across the whole codebase, so a single edit breaks thousands of call sites at once and no vertical slice can land green. Don't force it into a tracer bullet; sequence it as **expand–contract**. First expand: add the new form beside the old so nothing breaks. Then migrate the call sites over in batches sized by blast radius (per package, per directory), each batch its own ticket blocked by the expand, keeping CI green batch to batch because the old form still exists. Finally contract: delete the old form once no caller remains, in a ticket blocked by every migrate batch. When even the batches can't stay green alone, keep the sequence but let them share an integration branch that all block a final integrate-and-verify ticket; green is promised only there.

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each ticket, show:

- **Title**: short descriptive name
- **Blocked by**: which other tickets (if any) must complete first
- **What it delivers**: the end-to-end behaviour this ticket makes work

Ask the user:

- Does the granularity feel right? (too coarse / too fine)
- Are the blocking edges correct: does each ticket only depend on tickets that genuinely gate it?
- Should any tickets be merged or split further?

Iterate until the user approves the breakdown.

### 5. Write the tickets to the vault

Write one file per approved ticket into the Issue's `Tickets/` folder, named `<NN> - <Title>.md`, numbered from `01` in dependency order (blockers first). One ticket per file, never a single combined file. Keep `/ \ : # ^ [ ] |` out of the title, because it becomes a file name.

Use the template below. Under `## Blocked by`, link each blocking ticket with a vault-path wikilink.

Work the **frontier**: any ticket whose blockers are all done. For a purely linear chain that means top to bottom.

Do NOT modify `Spec.md`.

<ticket-template>

---
status: todo
---

## What to build

The end-to-end behaviour this ticket makes work, from the user's perspective, not a layer-by-layer implementation list.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2

## Blocked by

- [[Issues/<N> - <Issue name>/Tickets/<NN> - <Title>|<NN> - <Title>]] for each blocking ticket (vault path, as issue-vault writes it), or "None (can start immediately)".

</ticket-template>

Tickets are **portable**: `/to-notion` will copy them into Notion as tasks, and neither the Exploration files nor the full Spec will go with them (the Story only gets a short summary). So each ticket must stand on its own **without** the Spec: write into it every decision, rule, constraint, payload, test approach and out-of-scope note from the Spec that its implementer needs, rather than referring to the Spec. Never link to `Exploration/`, the `ℹ️` note, or a local path; inline the detail the implementer needs.

Avoid specific file paths or code snippets: they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.
