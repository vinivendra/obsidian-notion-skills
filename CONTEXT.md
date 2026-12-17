# Obsidian Skills

A personal fork of Matt Pocock's agent skills, loaded by Claude Code. The skills keep their working files in one Obsidian vault, described by the `issue-vault` skill.

## Language

**Vault**:
The Obsidian vault (its path is set per user; see `issue-vault`) that holds every Issue and each repo's domain docs.
_Avoid_: issue tracker, backlog

**Issue**:
One piece of work the user is doing, held as a folder under `Issues/` in the **Vault**. It originates from a **Story** in the team's Notion.
_Avoid_: feature

**Exploration**:
The folder inside an **Issue** for every working file produced while the problem is being explored. It stays local and is never copied to Notion.

**Spec**:
The `Spec.md` file of an **Issue**: the condensed, self-contained statement of the problem and the decisions, written by `to-spec`.

**Ticket**:
One tracer-bullet slice of a **Spec**, held as a file in the **Issue**'s `Tickets/` folder, written by `to-tickets`.
_Avoid_: issue (an **Issue** is the whole folder)

**Story**:
The page in the team's Notion board that an **Issue** originates from. After **hand-over** it holds the **Solução técnica** and is linked to the **Tasks**.

**Task**:
A page in the team's Notion Tasks database, linked to a **Story**. After **hand-over**, each **Ticket** lives on as one self-contained **Task**, written in Portuguese.

**Solução técnica**:
The last section of a **Story**: a short summary of the **Spec** for the team, mentioning the **Tasks** that build each part.

**Hand-over**:
The `to-notion` step that copies the **Tickets** into **Tasks**, writes the **Solução técnica**, and marks the **Spec** and **Tickets** out of date. Before it an **Issue** is vault-owned; after it, Notion-owned.

**Portable**:
The property of a **Spec** or **Ticket** that its body makes sense without any local-only file, because it will be copied to Notion.

**Hub**:
The `Hub.md` note at the root of an **Issue**: a Mermaid diagram of the work left and what blocks what (always first in the note), its phase, the next step, what waits on the user, the **Letters** and their PRs, and links to every other note. Written by `issue-flow`; read first by any fresh session.

**Letter**:
The A, B, C... label a **Task** gets at **hand-over**, in **Ticket** order. Tasks are referred to as `A PROJ-123` and their PRs as `A OS #18` (letter, repo initials, number).

**Orchestrator**:
The short-lived main session run by `issue-flow`: it reads the **Hub**, decides, delegates each **Task** to a session of its own (or a subagent, for a short job), checks the results, and writes the state back. Its sessions belong to it: the next orchestrator starts new ones.

**Wave**:
A set of PRs reviewed together because they stack or share a contract, so a fix in one is seen before the others are sealed.

**Seal**:
The approving comment the review skill leaves on a PR's current head. A PR goes to human review only once sealed.

## Relationships

- The **Vault** holds many **Issues**
- An **Issue** has at most one **Hub**
- An **Issue** has one **Exploration** folder, at most one **Spec**, and many **Tickets**
- A **Ticket** may be blocked by other **Tickets** of the same **Issue**
- A **Spec** and its **Tickets** are **Portable**; **Exploration** is not
- After **hand-over**, each **Ticket** becomes one **Task** on the **Story**, and the **Spec** is condensed into the **Solução técnica**; **Exploration** and `Grilling.md` stay in the **Vault** and remain valid
