# Notion side of an Issue

Once `/to-notion` has run, the Issue's Spec and Tickets live in Notion, and the local `Spec.md` and `Tickets/` are frozen. This file says where they live there and how to write them. Every skill that reads or writes them in Notion follows it.

## Language

Everything written to Notion is in Brazilian Portuguese, whatever language the vault files, the code or the conversation use. Keep code identifiers, error codes, repo names, file names and log lines exactly as they are; translate the prose around them.

## The Story

Each Issue originates from one page in the team's Notion: the **Story**. Its link is usually in the `ℹ️` note (often under a `Links` heading). If the note has no Notion link, or more than one candidate, ask the user for it. Never search Notion for a page with a similar title and assume it is the one.

Fetch the Story before writing anything. From it you need:

- **The tasks relation.** A relation property on the Story (named `Tasks` on the boards seen so far) pointing at the team's Tasks data source. Fetch that data source for its schema: the title property, the relation back to the Story, `Status` and its options, `Label` and its options. Read names and options from the schema every time; do not assume them from this file.
- **The tasks already linked.** Fetch each one. They are the current Tickets.
- **The `Solução técnica` section**, if the page already has one.

The Story's other sections (problem, outcome, journey, references) belong to the product side. Never edit them.

## Tasks (the Tickets in Notion)

One page in the Tasks data source per ticket, linked to the Story through the relation.

**Properties**

- **Title:** `[<repo>] <título em português>`, where `<repo>` is the code repo the task touches (`[payments-api] Mensagem de erro quando o pagamento falha`). Escape the brackets if the tool asks for it. A task that spans repos is usually two tasks; if it really is one, name the main repo.
- **Story relation:** the Story's URL.
- **Status:** the data source's default (`To do`) on creation.
- **Label:** the options that fit the repo (`Back-end`, `Mobile` and so on), chosen from the schema's options.
- Leave auto-filled and team-owned properties alone: ID, dates, assignee, pull requests. (The assignee is set later, when the user starts the task: see *Claiming a task*.)

**Body**

```markdown
## Bloqueada por

- <mention of each blocking task>   (or "Nenhuma (pode começar já).")

**Repo:** [<org>/<repo>](<repo URL>)

## O que construir

<the behaviour this task makes work, and everything needed to build it>

## Critérios de aceite

- [ ] <criterion>
```

Blocking edges are page mentions of the other tasks, so blockers must exist before the tasks they block: create tasks in dependency order.

**A task is self-contained.** The full Spec is not in Notion, only the short `Solução técnica`. So a task must carry every piece of context its implementer needs: the rule it implements, the decisions and constraints that bound it, the error payloads and numbers it relies on, how to test it (including dev-only fakes and test data), what must not change, and what is out of scope for it. When a ticket leaned on the Spec ("see the decision on X", a code like `RN-02`, a shared testing approach), write that content into the task. Duplication across tasks is fine; a dangling reference is not.

The portability rules still hold: no links to `Exploration/`, the `ℹ️` note or local paths; inline the evidence instead. No file paths or code snippets beyond what the ticket already justified.

## Claiming a task

Whenever the user starts work on a task, grilling it or implementing it, check its assignee (the person property the schema names for it) before anything else:

- **The user is assigned:** carry on.
- **Nobody is assigned:** assign the user's own Notion account, without asking first, and tell the user you did.
- **Someone else is assigned:** stop before any work. Tell the user who it is and wait for their go-ahead; then add the user without removing anyone, and say so.

`implement` also sets the task's `Status` to the in-progress option when it claims it; a grill leaves the status alone.

## `Solução técnica`

A section at the **end** of the Story page, under the heading `## Solução técnica`. It is a short, high-level summary of the technical solution for the team, not the Spec:

- One bullet per part of the solution, opening with a bold label (`**Erro tipado no back-end:**`), a few sentences each: what changes and the key decision behind it.
- Each bullet mentions the task or tasks that build it.
- A last bullet, `**Ordem:**`, says which tasks can start now and what each of the others waits on.

Leave out user stories, test plans, and anything already said in the product sections above it. Aim for something a teammate reads in two minutes.

If the section already exists, replace it in place; never add a second one.

## Writing to Notion

Notion is shared with the team, so before any write (other than claiming a task, above), show the user what will change (the new or changed tasks, the `Solução técnica` text, or a diff against what is there) and get a yes. After writing, fetch the pages again and check they read as intended.

## The out-of-date banner

After `/to-notion`, `Spec.md` and every ticket file get a banner as the first line of the body (right after the frontmatter):

```markdown
> ⚠️ **Out of date (<DD/MM/YYYY>).** Notion is now the source of truth: <Story URL>. Edit the Story and its tasks in Notion, not this file.
```

A ticket file's banner also links its own task: `... source of truth: <task URL> (Story: <Story URL>). ...`.

**An Issue is Notion-owned** when its `Spec.md`, or any of its ticket files, starts its body with a `> ⚠️` banner pointing at Notion (older Issues may say `Desatualizado` instead of `Out of date`). For a Notion-owned Issue:

- Read the Spec and Tickets from Notion: the Story (with its `Solução técnica`) and its tasks. The local files are history; use them only to understand how the work got there.
- Never edit `Spec.md` or the ticket files again, and never create new local tickets.
- `Exploration/`, `Grilling.md` and the `ℹ️` note keep working as before.
