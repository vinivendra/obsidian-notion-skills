---
name: to-spec
description: "Condense the current conversation and the Issue's Exploration notes into Spec.md in the Obsidian vault (or, once the Issue is in Notion, into the Story's Solução técnica and its tasks): no interview, just synthesis of what's already known."
disable-model-invocation: true
---

This skill takes the current conversation context, the Issue's Exploration notes and codebase understanding, and produces a spec. Do NOT interview the user; just synthesize what you already know.

Call the Skill tool with "issue-vault" for where Issues live, how to find the current one, and the rules for writing a Spec.

## If the Issue is already in Notion

If issue-vault says the Issue is Notion-owned, `Spec.md` is frozen: never edit it. The Spec now lives in Notion as the Story's `Solução técnica` plus the detail inside each task. Follow issue-vault's `NOTION.md` and:

1. Gather as in step 0 below, and also fetch the Story and its tasks.
2. Work out what the conversation and the new Exploration notes (usually a fresh `Grilling.md`) change: in the `Solução técnica`, and in each task whose content depends on a changed decision.
3. Show the user, in Portuguese, the new `Solução técnica` as a diff against the current one, and list each affected task with what would change in it. Get a yes, then write both. Tasks stay self-contained: a changed decision is rewritten inside every task that relies on it.
4. If the change needs tasks added, removed or re-sliced, write only the `Solução técnica` and tell the user to run `/to-tickets` for the rest.

Skip the rest of this skill.

## Process

0. Find the current Issue. Read its `ℹ️` note and every markdown file in `Exploration/` (`Plan.md`, `Verification.md`, `Future Directions.md` and whatever else is there). Read `Exploration/Grilling.md` first if it exists: it is the record of decisions settled in a `/grill-me` session, so its **Decisions** feed the spec's decisions directly, and every item still under **Open questions** is treated like an open `To do` item below. Open the raw artifacts (logs, traces) only as far as you need to pull out evidence. Where the notes disagree with each other or with the conversation, the conversation wins; tell the user about each contradiction you resolved.

   In the `ℹ️` note, look for two sections (issue-vault describes them):

   - **`Spec`**: the user's notes for this skill. Follow them when writing the spec.
   - **`To do`**: before writing anything, list every open item that the spec depends on (a decision not yet made, a fact not yet confirmed, a check not yet run) and remind the user of them. Ask whether to go ahead anyway. Do not put an unresolved item into the spec on your own: ask the user, item by item, whether it should be recorded there as an open question. Record the ones they approve in plain words, not as a pointer to the note. Leave unrelated items out, and never tick or edit the list yourself.

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Check with the user that these seams match their expectations.

3. Write the spec using the template below and save it as `Spec.md` in the Issue's folder, with the `repos` and `branch` frontmatter filled in as far as you know them. If a `Spec.md` already exists, tell the user what would change and get a yes before replacing it.

The spec is **portable**: `/to-notion` will later summarise it into the Notion Story and fold its detail into the tasks, and the Exploration files will not go anywhere. Condense them, don't point at them. A reader who has only the spec must be able to follow every decision, so inline the evidence a decision rests on, trimmed to the part that matters, and never link to `Exploration/`, the `ℹ️` note, or a local path. The Exploration files stay where they are; do not delete or edit them.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG, numbered list of user stories. Each user story should be in the format of:

1. As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec.

## Further Notes

Any further notes about the feature.

</spec-template>
