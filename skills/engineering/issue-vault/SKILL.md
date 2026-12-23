---
name: issue-vault
description: Where Issues, their Hub, Specs, Tickets, Exploration and Validation notes live, in the Obsidian vault and, once handed over, in the Notion Story and its tasks, and the rules for reading and writing them. Use whenever work touches an Issue's Spec.md, Tickets, Exploration or Validation folder, its Notion Story or tasks, when a skill needs to find the current Issue, or when the user mentions the vault, an Issue folder, an Issue by number ("Issue 3"), or a ticket's status.
---

# Issue Vault

All specs, tickets, exploration and validation notes live in one Obsidian vault, not in the code repo. The vault path is personal, so these skills do not hard-code it: below, `<vault>` stands for it. Find it in this order:

1. A line `Issue vault: <path>` in the user's Claude Code instructions (usually `~/.claude/CLAUDE.md`, which is already in context).
2. The path already established earlier in this conversation.
3. Otherwise ask the user once. Then offer to add the line `Issue vault: <path>` to `~/.claude/CLAUDE.md`, so later sessions do not ask again.

All paths below are relative to `<vault>`.

The vault is plain markdown on disk. Read and write it with the normal file tools. Paths contain spaces, accents and emoji, so quote them in shell commands.

## Projects

The vault is laid out in one of two ways, and may mix them: an `Issues/` folder at its root (a single project), or one folder per project, each with its own `Issues/` (`<vault>/<Project>/Issues/`).

`<root>` is the folder that holds the Issue's `Issues/`:

- **The user names only an Issue** ("Issue 3"): assume there is only one project, so `<root>` is `<vault>`.
- **The user names a project and an Issue** ("Project Issue 3"): `<root>` is `<vault>/<Project>`, the folder matching that name. If none matches, list the project folders and ask.

A project established earlier in this conversation stays in force until the user names another. If `<root>/Issues/` does not exist, list the projects that have an `Issues/` folder and ask which one.

Everywhere in these skills, `Issues/` means `<root>/Issues/` and `Tech/` means `<root>/Tech/`. When code work names no project and `<vault>/Tech/<repo>/` does not exist, look for `<vault>/*/Tech/<repo>/`; if several match, ask which project. Issue numbers count separately in each project, so when a project is in use, mention it along with the number (`Project Issue 3`), including in any line the user is meant to type later.

## Layout

```
Issues/
└── <N> - <Issue name>/         ← e.g. 3 - Search error screen
    ├── ℹ️ <Issue name>.md      ← the user's own organising note (read-only)
    ├── Hub.md                  ← where the Issue stands, opening with the diagram of what is left, by /issue-flow
    ├── Exploration/            ← working files while the problem is explored
    │   ├── Plan.md
    │   ├── Verification.md     ← verification notes taken while exploring
    │   ├── Future Directions.md
    │   ├── Grilling.md         ← decisions from /grill-me, read by /to-spec
    │   └── ...                 ← research, logs, traces, handoffs
    ├── Spec.md                 ← the condensed spec (frozen once in Notion)
    ├── Tickets/
    │   ├── 01 - <Title>.md
    │   └── 02 - <Title>.md
    ├── Validation/             ← one note per implemented task, by /validation-note
    │   └── A - PROJ-123 - <Short name>.md
    └── Artifacts/              ← interactive walkthroughs of the Issue's PRs, by /pr-artifact
        ├── A - <artifact name>.json   ← the source, edited on new commits
        └── A - <artifact name>.html   ← the built page, as published on the PR
```

Other notes linked from the Hub (`Planning.md`, `Reviews.md`, `Deploy.md` and any the Issue needs) also sit at the Issue's root.

Each Issue starts as a page in the team's Notion, and the user creates its folder. Never create an Issue folder unless the user asks.

### Issues are numbered

Every Issue folder's name starts with its number: `<N> - <Issue name>`, counting up from 0. The number is the Issue's short name: when the user says "Issue 3", they mean the folder in `Issues/` whose name starts with `3 - `. A new folder takes the next number after the highest one in `Issues/`; numbers are never reused or changed. The `ℹ️` note inside keeps the bare `<Issue name>`, without the number.

When you mention an Issue to the user, call it `Issue <N>` and add the name the first time. Create `Exploration/`, `Spec.md`, `Tickets/`, `Validation/` and `Artifacts/` lazily, when there is something to put in them.

## Rules

### The `ℹ️` note is read-only

The file whose name starts with `ℹ️ ` is the user's personal organising note. Read it freely: it is the best source of context and usually holds the link to the Notion page. Never edit, move or rename it unless the user gives permission in this conversation, for that specific change. Progress and state go in `Hub.md`, never here.

### The Hub is where the Issue stands

`Hub.md` says which phase the Issue is in, what comes next, what waits on the user, the task letters and their PRs, and links every other note a later step may need. When it exists, read it first: it is the quickest way into the Issue for a fresh session. It opens with a diagram of the work left. Its format belongs to the `issue-flow` skill; other skills read them and leave writing them to `issue-flow`, except `to-notion`, which fills the Hub's task table at hand-over.

### Task letters

At hand-over every task gets a letter (A, B, C...) in ticket order, recorded in the Hub's task table. Refer to a task as `<letter> <task ID>` (`A PROJ-123`) and to a PR as `<letter> <repo initials> #<number>` (`A OS #18`), where the initials are the first letter of each hyphen-separated word of the repo's name. Once letters exist, never reassign one without asking the user.

The note may carry sections addressed to the skills. Match headings at any level, ignoring case:

- **`Spec`** and **`Tickets`**: the user's standing notes for whichever skill writes that artifact (what to include or leave out, structure, language, granularity). Treat them as instructions from the user, and where they conflict with a skill's defaults, the note wins.
- **`To do`**: the user's own checklist. Ignore items marked `- [x]` (done) or `- [-]` (dropped). Every other item is open, whatever its marker (`- [ ]`, `- [/]`, or anything else). An open item may be something the user has to do or decide before the work can move on.

### Exploration is the working area

Anything produced while the problem is being explored goes in `Exploration/`: plans, verification notes, research, logs, traces, handoffs, prototype write-ups. Not the code repo, and not a temp directory.

Before creating a file, look at what is already there. Update the existing `Plan.md` instead of writing a near-duplicate beside it.

`Verification.md` holds the verification notes taken during exploration (environments, test data, traps, checks already tried). It stays there once implementation starts; the Validation notes read it rather than replace it.

### Validation is the reviewer's tour

Once a task is implemented, `Validation/` holds one note per task explaining what its branches changed and how to check it by hand. The `validation-note` skill writes and refreshes them, and owns their format.

- **Name:** `<L> - PROJ-XXXX - <Short name>.md`. `<L>` is the task's letter from the Hub; `PROJ-XXXX` is the task's ID in Notion; the short name is a few English words. Before hand-over (no letter, no ID yet), use the ticket's number, `NN - <Short name>.md`, and rename the note (fixing any wikilinks to it) once the letter and ID exist. Notes named `NN - PROJ-XXXX - ...` by older Issues keep their names.
- **Local:** like `Exploration/`, it is never copied to Notion, so it may link `Exploration/` files and local paths. Specs and Tickets must still not link to it.
- **Never a work log:** a note describes the accumulated state of the task's branches, not one commit after another.
- **Prod checks live in two places that must match:** the PR's verify section (the source of truth) and the note's last section, *How to verify in prod*, which adds the commands and setup. A change to either is made to both.

### Artifacts are kept to be republished

A PR's walkthrough is updated from its `.json` whenever the PR gets new commits, so every one made for an Issue is saved here, published or not, and linked from the Hub's **Files**. Like `Validation/`, the folder is never copied to Notion. The `pr-artifact` skill owns the format.

### Notion takes over after `/to-notion`

An Issue moves through two phases:

1. **Vault-owned.** `/grill-me`, `/to-spec` and `/to-tickets` write `Grilling.md`, `Spec.md` and `Tickets/` here.
2. **Notion-owned.** `/to-notion` copies the Tickets into the Notion Story as tasks, adds a `Solução técnica` summary to the Story, and marks `Spec.md` and the ticket files with an out-of-date banner. From then on the Spec and Tickets are read and changed only in Notion, always in Portuguese. `Exploration/`, `Grilling.md` and the `ℹ️` note stay valid and writable.

Before reading or writing a Spec or Ticket, check which phase the Issue is in. If it is Notion-owned, or you are about to write to Notion, read [NOTION.md](./NOTION.md) first: it defines the banner, where the Story and its tasks are, and the format for writing them. When the user starts work on a Notion task (grilling or implementing it), claim it as NOTION.md's *Claiming a task* says.

### Spec and Tickets are portable

`Spec.md` and every file in `Tickets/` will be copied into Notion for the team by `/to-notion`. `Exploration/` and the `ℹ️` note will not be copied. Only a short summary of the Spec goes to Notion, so each Ticket must also carry everything its implementer needs from the Spec. So the body of a Spec or Ticket must make sense to a teammate who has nothing else:

- No links or references to `Exploration/` files, the `ℹ️` note, or any local path. "See the trace" is a dead end in Notion.
- When a decision rests on evidence that lives in `Exploration/`, inline the part that matters, trimmed to the minimum (the three log lines, the measured number, the error payload), and say what it shows.
- Allowed links: the Spec and its sibling Tickets, and URLs a teammate can open (Notion, Figma, the repo host, dashboards).
- Frontmatter is local bookkeeping. Nothing a reader needs may live only there.

Link between the Spec and its Tickets with vault-path wikilinks and an alias, because note names repeat across Issues. A vault path starts at `<vault>`, so inside a project prefix these with `<Project>/`:

```
[[Issues/<N> - <Issue name>/Tickets/01 - <Title>|01 - <Title>]]
[[Issues/<N> - <Issue name>/Spec|Spec]]
```

## Naming the chat and filing it in the sidebar

When a chat is about an Issue (usually because the user said "Issue N"), once the Issue is resolved, do this once, at the start, without asking:

In a project, section names and titles start with the project's name, then the Issue's number: `<Project> <N> <rest>`.

- **Section.** Look at the sidebar sections (`mcp__ccd_sidebar__list_sections`). If one is named `<N> Dev` (`1 Dev`; in a project, `<Project> <N> Dev`, `Project 1 Dev`), move this session into it (`mcp__ccd_sidebar__move_sessions`). If there is none, leave the session where it is; never create the section.
- **Title** (`mcp__ccd_session_mgmt__set_session_title`):
  - About one task: the task's letter, then the step the chat is starting on, nothing else: `<letter> <step>` (`A Grill`, `B Implementation`, `C Reviews`, `D Exploration`). The section already carries the Issue's number, so the title leaves it out. In a project, the title is `<Project> <N> <letter> <step>` (`Project 1 A Grill`). The step is one word, in English: `Grill`, `Exploration`, `Planning`, `Implementation`, `Validation`, `Reviews`, `Deploy`, or another single word when none of these fits.
  - About the Issue as a whole: the Issue's number and a very short title: `<N> <title>` (`1 Error screen`; in a project, `Project 1 Error screen`). When unsure of the title, or when the user is starting a new Issue, use `<N> Orchestration` (`<Project> <N> Orchestration`), unless a session with that name already exists (check with `mcp__ccd_session_mgmt__list_sessions`); then pick a short title for what this chat is about.
- Rename again only if the chat moves to a different task or step, and say so. If a tool call fails, say so in one line and carry on.

## Finding the current Issue

Resolve the Issue in this order, and stop at the first hit:

1. The user named it, by number ("Issue 3": the folder starting with `3 - `) or by name, or passed a path inside its folder. Once found, read its `Hub.md` (or, before there is one, its `ℹ️` note) for context before acting.
2. It was already established earlier in this conversation.
3. A `Spec.md` whose frontmatter matches the current code repo and branch: `repos` contains the repo's folder name and `branch` contains the output of `git branch --show-current`. Search with `grep -l` over `<vault>/Issues/*/Spec.md` and `<vault>/*/Issues/*/Spec.md`; the match sets `<root>`.
4. Otherwise list the folders in `Issues/` (with projects, each project's) and ask the user which one. Do not guess from a loose name match.

## Spec frontmatter

```yaml
---
repos:
  - mobile-app
branch:
  - feat/search-error-screen
---
```

`repos` lists the code repos the Issue touches (folder names). `branch` lists the working branch names. Both are lists so an Issue can span repos. Fill in whatever is known when the Spec is written; whoever starts implementation adds the branch if it is missing.

## Ticket state

This section covers vault-owned Issues. In a Notion-owned Issue, a ticket's state is its task's `Status` property in Notion, and the frozen local `status` is ignored.

Each ticket file carries one frontmatter property:

```yaml
---
status: todo
---
```

`status` is one of `todo`, `in-progress`, `done`.

Blocking edges live in the ticket **body**, under a `## Blocked by` heading, as wikilinks to sibling tickets. They are in the body, not the frontmatter, because a teammate reading the ticket in Notion needs them.

- **Unblocked**: every ticket it lists under `## Blocked by` is `done`.
- **Frontier**: the tickets that are `todo` and unblocked. The lowest number goes first.
- **Claim**: set `status: in-progress` and save, before any work.
- **Finish**: tick the acceptance criteria that now hold, then set `status: done`.

Notes taken while working a ticket go in `Exploration/`, not in the ticket. The ticket states what to build; it is not a work log.

## Domain docs

The glossary (`CONTEXT.md`) and ADRs for a code repo live in the same vault, under `<root>/Tech/<repo>/`. Call the Skill tool with "domain-modeling" for the layout and formats.
