# Implementation

Turn the exploration and planning outcome into official tasks, then into code on draft PRs.

## 1. Spec, tickets, hand-over (this chat)

These are conversations with the user, so they run here, one after the other:

1. `to-spec`: condense Exploration, Grilling and Planning into `Spec.md`.
2. `to-tickets`: slice it into tickets with their blocking edges. Ask the user which tickets are mechanical (clear enough for a cheaper model).
3. `to-notion`: hand the tickets over. It assigns the letters and fills the Hub's task table.

Each of these is user-invoked: read its `SKILL.md` and follow it here.

Then add the diagram to the top of the Hub from the tickets' blocking edges, per [DIAGRAM.md](../DIAGRAM.md).

## 2. Code (one subagent per task)

Implement tasks in dependency order. A task starts only when everything it is blocked by is merged or at least sealed, so later review changes do not ripple into it. Two tasks may run at once only when they touch different repos and share no contract; ask first, per the cost gate. When asking, say that a yes also covers pushing, opening the draft PRs and writing the Validation note, and quote that yes in the brief.

For each task, one subagent (`opus`, `medium`; `sonnet`, `medium` for a mechanical task) with this job:

- Follow `implement`'s `SKILL.md` for this one task, on its branch. Claim the Notion task first: if nobody is assigned, assign the user and report that you did; if someone else is, stop before claiming it and report who, and the orchestrator asks the user.
- Run the hand-over step the user agreed to: push, open the PRs **in draft** with the PR skill named in the config, and write the Validation note. Skip opening the editor.
- Add each PR's verify section (heading named in the config) as `implement` says: what to check in production after the deploy, or why nothing applies. Pass the same text to `validation-note`, whose last section, *How to verify in prod*, is its runnable version (setup, commands, checkboxes); the two must say the same.
- Report: the PR links, the head SHA of each, the Validation note's path, the new scenarios, the verify-section text, and anything that needs a decision.

Check the report against the PRs, then show the user the verify-section text with the next batch of results. If they change it, resume the task's subagent to update the PR body and the note's last section together.

## Done when

A task's PRs are open in draft with the verify section, and its Validation note exists. Set the task's phase to `Validation`, put "validate <letter>" under **Waiting on you** with the note's link, and make the validation box `ready` in the diagram.
