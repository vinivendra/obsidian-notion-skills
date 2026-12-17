# Hub.md format

`Hub.md` sits at the root of the Issue folder. It is the first thing every session reads, so it stays short: everything long lives in the notes it links. Only the orchestrator writes it (and `to-notion`, which fills the task table at hand-over).

Once the Issue has tasks, the Hub opens with the diagram of the work left: the note starts with one empty line, then the Mermaid block, in the format of [DIAGRAM.md](./DIAGRAM.md). Nothing goes above it, so the Hub has no frontmatter; its phase and date go in the first line under the heading. Before hand-over there is no diagram, and the note starts with one empty line, then the heading.

````markdown

```mermaid
flowchart TD
  (the diagram, per DIAGRAM.md)
```

# Hub

**Phase:** Implementation · **Updated:** 2026-12-04

**Next:** C: open the draft PR in order-service (C's session, sonnet).

## Waiting on you

- Validate A (A PROJ-101, [[Validation/A - PROJ-101 - Flags|note]])
- Decide findings 1-4 for B OS #18 (see [[Reviews#B OS 18]])

## Tasks

| Letter | Task | Code | PRs | Phase | Waiting on |
| --- | --- | --- | --- | --- | --- |
| A | Flags | PROJ-101 | A BA #12, A EM #7 | Validation | you |
| B | Order errors | PROJ-102 | B OS #18 | Bot reviews | you (findings) |
| C | App screen | PROJ-103 | | Implementation | |

## Files

- [[Exploration/Plan|Plan]]
- [[Reviews]]: review rounds and pending findings, per PR
- [[Deploy]]: production checks

## Decisions

- 2026-12-01: A and B are reviewed in one wave (B consumes A's flag contract).

## Log

- 2026-12-04: B sealed on 1a2b3c4; A waiting on validation.
````

## Fields

- **Diagram**: the work left and what blocks what, per [DIAGRAM.md](./DIAGRAM.md). Always first in the note, after one empty line.
- **Phase**: the Issue's phase, the earliest phase of any open task. One of `Exploration`, `Planning`, `Implementation`, `Validation`, `Bot reviews`, `Human reviews`, `Deploy`, `Done`. **Updated** is the date of the last edit.
- **Next**: exactly one action, who does it, and on which model when it is delegated. A fresh session starts from this line.
- **Waiting on you**: plain bullets (never checkboxes), each one thing the user has to do or decide, with a link to where the detail is. Empty means nothing waits on the user.
- **Tasks**: one row per task, empty until hand-over. PR references use the letter form (`A BA #12`). **Phase** per task uses the same values as the Issue's **Phase**. **Waiting on** is `you`, a reviewer's name, `CI`, another letter, or empty. A task marked mechanical gets `(mechanical)` after its name; the orchestrator may give it a cheaper model.
- **Files**: a link to every note of this Issue that a later step may need. The default set is `Exploration/` (with its `Plan.md`), `Planning.md`, `Validation/`, `Reviews.md` and `Deploy.md`, each created only when there is something to put in it. Add, split or merge notes when the Issue calls for it; the Hub is where a session finds them.
- **Decisions**: dated, one line each, only decisions that a later session must respect (wave grouping, an agreed order, something the user ruled out). Detail goes in the linked note.
- **Log**: dated, one line per step that changed the state, newest last. Keep the last eight; delete older lines.

Write the Hub in English, whatever language the Issue's other notes use.
