# Engineering

Skills I use daily for code work.

## User-invoked

Reachable only when you type them (Claude Code: `disable-model-invocation: true`; Codex: `policy.allow_implicit_invocation: false` in `agents/openai.yaml`).

- **[grill-with-docs](./grill-with-docs/SKILL.md)**: Grilling session that also builds your project's domain model, sharpening terminology and updating `CONTEXT.md` and ADRs inline.
- **[improve-codebase-architecture](./improve-codebase-architecture/SKILL.md)**: Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick.
- **[to-spec](./to-spec/SKILL.md)**: Condense the current conversation and the Issue's Exploration notes into `Spec.md` in the Obsidian vault. No interview, just synthesis.
- **[to-tickets](./to-tickets/SKILL.md)**: Break the Issue's `Spec.md`, a plan, or a conversation into tracer-bullet tickets, each declaring its blocking edges, one file per ticket in the Issue's `Tickets/` folder.
- **[to-notion](./to-notion/SKILL.md)**: Copy the Issue's Tickets into the Notion Story as self-contained tasks, add a `Solução técnica` summary to the Story, and mark `Spec.md` and the ticket files out of date. From then on Notion is the source of truth.
- **[implement](./implement/SKILL.md)**: Build the work described by a spec or set of tickets, driving `/tdd` at pre-agreed seams and closing out with `/code-review` before committing, then (on a yes) opening draft PRs and writing the task's Validation note.
- **[pr-review](./pr-review/SKILL.md)**: Work through the open review comments on a task's or an Issue's PRs, whole or one stage at a time: judge each against the code, and once you agree the plan, fix the valid ones, refresh the Validation note, push and rerun the bot review only if the fixes need it, then post `[claude]` replies on GitHub once you say ok.
- **[issue-flow](./issue-flow/SKILL.md)**: Orchestrate an Issue from exploration to production: read its Hub, hand task work to subagents, batch the user's decisions, check the results, and keep the Hub so a fresh orchestrator can take over. Reads a gitignored `config.local.md` for personal tooling.

## Model-invoked

Model- or user-reachable (rich trigger phrasing so the model can reach for them).

- **[prototype](./prototype/SKILL.md)**: Build a throwaway prototype to answer a design question: a single shareable HTML file for state/logic, or several toggleable UI variations.

- **[diagnosing-bugs](./diagnosing-bugs/SKILL.md)**: Disciplined diagnosis loop for hard bugs and performance regressions: build a feedback loop that goes red on this bug → minimise → hypothesise → instrument → fix → regression-test.
- **[research](./research/SKILL.md)**: Investigate a question against high-trust primary sources and capture the findings as a cited Markdown file in the Issue's `Exploration/` folder, run as a background agent.
- **[tdd](./tdd/SKILL.md)**: Test-driven development with a red-green-refactor loop. Builds features or fixes bugs one vertical slice at a time.
- **[domain-modeling](./domain-modeling/SKILL.md)**: Actively build and sharpen a project's domain model by challenging terms, stress-testing with scenarios, and updating `CONTEXT.md` and ADRs inline.
- **[issue-vault](./issue-vault/SKILL.md)**: Where Issues, Specs, Tickets and Exploration notes live in the Obsidian vault, how to find the current Issue, and the rules for writing files that will later be copied to Notion.
- **[validation-note](./validation-note/SKILL.md)**: Write or refresh a task's note in the Issue's `Validation/` folder: PR links, thin top-down Mermaid diagrams, what each file does, what needs a human look, and a step-by-step validation checklist the user ticks off.
- **[pr-artifact](./pr-artifact/SKILL.md)**: Build an interactive walkthrough of a pull request (a before/after simulator, optional architecture map and sequence diagrams, and a code tour, from a JSON spec), keep it in the vault, and publish it as a GitHub Pull Request Artifact. Moves the page to new commits, and publishes screen recordings of the app as a second artifact.
- **[codebase-design](./codebase-design/SKILL.md)**: Shared discipline and vocabulary for designing deep modules: small interfaces, clean seams, testable through the interface.
- **[code-review](./code-review/SKILL.md)**: Two-axis review of the diff since a fixed point: **Standards** (does it follow the repo's coding standards, plus a Fowler smell baseline?) and **Spec** (does it faithfully implement the originating issue/spec?), run as parallel sub-agents.
- **[resolving-merge-conflicts](./resolving-merge-conflicts/SKILL.md)**: Work through an in-progress git merge or rebase conflict hunk by hunk, resolving by intent traced to each side's primary source, then finish the operation, never `--abort`.
- **[wizard](./wizard/SKILL.md)**: Generate an interactive bash wizard that walks a human through steps only they can perform: provisioning infrastructure, setting up credentials or CI secrets, walking an unfamiliar third-party dashboard, or running a one-off migration or cutover.
