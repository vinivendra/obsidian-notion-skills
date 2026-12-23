# issue-flow config (example)

Copy this file to `config.local.md` in the same folder and fill it in. `config.local.md` is ignored by git: put anything specific to your team or company there, never in the committed files.

## Tools

- **PR skill:** the skill that opens and edits PRs (for example `/open-pr`). Without one, use `gh pr create --draft`.
- **Review skill:** the skill that runs the review bots and seals a PR with an approving comment (for example `/code-review`). What a seal looks like, anything to do after posting one, and how to handle the skill's updates (for example: pre-approved, checked before each batch).
- **Notion write tool:** how to write to Notion (a CLI such as `ntn`, or the Notion MCP), and why.

## PRs

- **Verify-section heading:** the heading of the PR body section that says how to check the change in production (for example `## How to verify after deploy`), its language, and where in the body it goes.
- **Reference PR:** a link to a PR whose body shows the expected shape.
- **Gatekeepers:** bots or people that block a PR, and what each needs.

## Tasks

- **Task code:** the prefix of task IDs in the tracker (for example `PROJ`).
- **Repo initials overrides:** any repo whose initials should not follow the default rule.

## Notion Story

- **Prod checks heading:** the heading on the Story body under which production checks go.
- Anything else about the Story's layout a step must respect.

## Environment

- **Deploy on merge:** whether merging a PR deploys it to production on its own (the default the skill assumes), and any repo that is released separately instead (for example a mobile app that ships through the stores), with how and when that release happens.

- Rules about environments (for example: never deploy to a shared dev environment; validate locally).

## Subagents and shared resources

- **Language:** the language to talk to the user in, if it differs from the Hub's.
- **Standing permissions:** what subagents may do without asking each time (for example: use the test phone), and what always needs a yes.
- **Devices, simulators and ports:** each one that only one subagent can use at a time, and how to check that it is free.
- **Slow tests:** per project, how to run one test file, how to reset the app, and where the full recipe is written.
