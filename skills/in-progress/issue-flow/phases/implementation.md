# Implementation

Turn the exploration and planning outcome into official tasks, then into code on draft PRs.

## 1. Spec, tickets, hand-over (this thread)

These are conversations with the user, so they run here, one after the other:

1. `to-spec`: condense Exploration, Grilling and Planning into `Spec.md`.
2. `to-tickets`: slice it into tickets with their blocking edges. Ask the user which tickets are mechanical (clear enough for a cheaper model).
3. `to-notion`: hand the tickets over. It assigns the letters and fills the Hub's task table.

Each of these is user-invoked: read its `SKILL.md` and follow it here.

Then add the diagram to the top of the Hub from the tickets' blocking edges, per [DIAGRAM.md](../DIAGRAM.md).

## 2. Code (workers)

Implement tasks in dependency order. A task starts only when everything it is blocked by is merged or at least sealed, so later review changes do not ripple into it. Two tasks may run at once only when they touch different repos and share no contract; ask first, per the cost gate.

For each task, one worker (`opus`, `medium`; `sonnet`, `medium` for a mechanical task) with this job:

- Follow `implement`'s `SKILL.md` for this one task, on its branch. If the Notion task already has someone else assigned, stop before claiming it and report who; the coordinator asks the user.
- The user already agreed to the hand-over step: push, open the PRs **in draft** with the PR skill named in the config, and write the Validation note. Skip opening the editor.
- Draft each PR's verify section (heading named in the config): what to check in production after the deploy, or why nothing applies. Return the draft; do not put it in the PR body yet. Pass the same draft to `validation-note`, whose last section, *How to verify in prod*, is its runnable version (setup, commands, checkboxes); the two must say the same.
- Return: the PR links, the head SHA of each, the Validation note's path, the new scenarios, the verify-section drafts, and anything that needs a decision.

Show the verify-section drafts to the user in the next batched message. After their ok, a mechanical worker adds them to the PR bodies; if the user changes a draft, the same worker has `validation-note` update section 7 to match.

The worker does not start the next task and does not touch the Hub.

## Done when

A task's PRs are open in draft with the verify section, and its Validation note exists. Set the task's phase to `Validation`, put "validate <letter>" under **Waiting on you** with the note's link, and make the validation box `ready` in the diagram.
