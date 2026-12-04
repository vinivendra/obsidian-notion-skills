# Remaining work.md format

`Remaining work.md` sits at the root of the Issue folder, next to `Hub.md`. It holds one Mermaid diagram and nothing else: the user reads it at a glance, and the coordinator reads it as the dependency graph between work items (what blocks what, which PRs share a review wave). Only the coordinator edits it.

Create it at hand-over, when the tasks exist. Before that there is nothing to draw.

## Template

````markdown
```mermaid
flowchart TD
  classDef ready fill:#d8f5d0,stroke:#3a8a2e,color:#111
  classDef people fill:#fff1c2,stroke:#b38600,color:#111
  classDef prod fill:#dde8ff,stroke:#3557b7,color:#111
  classDef anchor display:none

  top[ ]:::anchor
  top ~~~ A1 & B1 & C1
  top ~~~ A1 & B1 & C1

  subgraph A["A · Flags"]
    A1["A BA #12: your manual validation"]:::ready
    A2["A BA #12: bot review"]
    A3["A BA #12: human review + fixes"]:::people
    A4["A: merge, deploy, verify in prod"]:::prod
  end

  subgraph B["B · Order errors"]
    B1["B OS #18: decide findings 1-4"]:::ready
    B2["B OS #18: human review + fixes"]:::people
  end

  subgraph C["C · App screen"]
    C1["C: implement"]:::ready
  end

  A1 --> A2 --> A3 --> A4
  B1 --> B2
  A2 --> B2
  B2 --> Z
  A4 --> Z
  C1 --> Z
  Z["Issue: end-to-end check in prod"]:::prod
```
````

## Rules

- **The diagram is the first thing in the note.** Nothing above it, nothing below it.
- **One subgraph per task**, titled `<Letter> · <short name>`. Work that belongs to no task (the final end-to-end check) sits outside the subgraphs.
- **One box per real work item**: implement, validate, a review round, a decision the user owes, merge, deploy, a prod check. No boxes for tracker bookkeeping (moving a Notion status), since that follows from the PR state.
- **Box labels** open with the letter and, when the box is about one PR, the PR reference: `A BA #12: human review + fixes`. Keep them short; break long ones with `<br/>`.
- **Node IDs** are the letter plus a number (`A1`, `A2`); outside tasks use `Z`, `Z2`.
- **Colours** (and nothing else):
  - `ready`: can start now, whoever does it, the user included.
  - `people`: waits on other people (reviewers, another team, a release train).
  - `prod`: happens in production.
  - No class: blocked by an arrow coming in.
- **Arrows** mean "must finish before". Add an arrow between tasks only for a real dependency: a stacked branch, a contract one consumes, a deploy order.
- **First boxes on top.** Mermaid pushes the first box of a short branch down towards what it feeds. The hidden `top` node pins it: list every branch's first box (a box with no arrows coming in) on the `top ~~~` line, and repeat the line once more than the most arrows leaving any of those boxes (two lines when each has one arrow out, three when one has two). Update both lines whenever a first box changes.
- **When a box is done**, delete it and every arrow that touches it, then recolour whatever became ready. When a task's last box goes, delete its subgraph.
