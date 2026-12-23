# Hub diagram format

The Hub opens with one Mermaid diagram of the work left: the user reads it at a glance, and the orchestrator reads it as the dependency graph between work items (what blocks what, which PRs share a review wave). Only the orchestrator edits it.

Add it at hand-over, when the tasks exist. Before that there is nothing to draw.

## Template

````markdown

```mermaid
flowchart TD
  classDef ready fill:#d8f5d0,stroke:#3a8a2e,color:#111
  classDef people fill:#fff1c2,stroke:#b38600,color:#111
  classDef anchor display:none

  top[ ]:::anchor
  top ~~~ A1 & B1 & C1
  top ~~~ A1 & B1 & C1

  A1["A BA #12: your manual validation"]:::ready
  A2["A BA #12: bot review"]
  A3["A BA #12: human review + fixes"]
  A4["A: merge, verify in prod"]

  B1["B OS #18: human review + fixes"]:::people
  B2["B OS #18: merge"]

  C1["C: implement"]:::ready

  A1 --> A2 --> A3 --> A4
  B1 --> B2
  A2 --> B2
  B2 --> Z
  A4 --> Z
  C1 --> Z
  Z["Issue: end-to-end check in prod"]
```

# Hub

(the rest of the Hub, per HUB.md)
````

## Rules

- **The diagram is the first thing in `Hub.md`**, after one empty line: the note starts with a blank line, then the opening fence. Nothing goes above it, so the Hub has no frontmatter. The rest of the Hub follows the closing fence, per [HUB.md](./HUB.md).
- **No subgraphs.** They break the first-boxes-on-top rule below (Mermaid lays each one out on its own). The letter at the start of every label already groups a task's boxes.
- **One box per real work item**: implement, validate, a review round, a decision the user owes, merge, a prod check. No boxes for tracker bookkeeping (moving a Notion status), since that follows from the PR state, and no deploy box, since merging deploys; the one exception is a repo the config lists as released separately, whose release gets its own box before its prod check.
- **Box labels** open with the letter and, when the box is about one PR, the PR reference: `A BA #12: human review + fixes`. Keep them short; break long ones with `<br/>`.
- **Node IDs** are the letter plus a number (`A1`, `A2`); outside tasks use `Z`, `Z2`.
- **Colours** (and nothing else):
  - Only first boxes (no arrow coming in) get a colour. Every other box has no class: it is blocked by an arrow coming in.
  - `ready` (green): the user can act on it now. It is never blocked.
  - `people` (yellow): blocked by something that is not in the diagram, such as another person's review, another team or a release train.
  - No blue: a box that happens in production gets no colour of its own.
- **Arrows** mean "must finish before". Add an arrow between tasks only for a real dependency: a stacked branch, a contract one consumes, a merge order (merging deploys, so merge order is deploy order).
- **First boxes on top.** Mermaid pushes the first box of a short branch down towards what it feeds. The hidden `top` node pins it: list every branch's first box (a box with no arrows coming in) on the `top ~~~` line, and repeat the line once more than the most arrows leaving any of those boxes (two lines when each has one arrow out, three when one has two). Update both lines whenever a first box changes.
- **When a box is done**, delete it and every arrow that touches it, then recolour whichever box became a first box: `ready` if the user can act on it now, `people` if it waits on something outside the diagram.
