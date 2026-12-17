---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

Call the Skill tool with "issue-vault" to find the current Issue, then read its `Spec.md` and the files in `Tickets/`. If the Spec's frontmatter is missing the current repo or branch, add it.

When there are tickets, work the frontier one ticket at a time: claim the ticket before starting, and finish it (tick its acceptance criteria, set its status) once its work is committed. Notes you take along the way go in the Issue's `Exploration/` folder, not in the ticket.

If the Issue is Notion-owned (issue-vault explains how to tell), the tickets are the Story's tasks in Notion: read them and the Story's `Solução técnica` there, not the frozen local files. Claim a task by setting its `Status` to the in-progress option and assigning it to the user (the person property the schema names for the assignee, set to the user's own Notion account). If someone else is already assigned, stop before claiming or writing any code: tell the user who it is and wait for their go-ahead; then add the user without removing anyone; when its work is committed, tick its acceptance criteria in the task page and leave later statuses (review, deploy, done) to the team's own flow. Never edit the local `Spec.md` or ticket files.

Use /tdd where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, use /code-review to review the work.

Commit your work to the current branch.

## Hand over for review

Then ask the user one question: push the branches and open (or update) the draft PRs, and write or refresh the Validation notes? Do none of it without a yes, and do only the parts they agree to.

1. **Push and open draft PRs**, one per repo the work changed. Always open them as drafts; they leave draft only when ready for human review. If the user's setup names a PR skill (in `issue-flow`'s `config.local.md` or the user's own instructions), open them with it. Title: `<type>: <short summary> (PROJ-XXXX)`, where `<type>` is the conventional-commit type that fits the task (`feat`, `fix`, `refactor`, `chore` and so on) and `PROJ-XXXX` is the task's ID in Notion; leave the ID out while the task has none. Body: the link to the Notion task, when there is one, and a few lines on what the PR does, plus the verify section (what to check in production after the deploy, or why nothing applies) when the user's setup asks for one (`issue-flow`'s `config.local.md` names its heading). Add the verify text without asking first, and show it to the user in the report. If a PR already exists for the branch, push only, and first check whether this run's commits change what is true in production (a log field, a resource name, a new dependency on another deploy, a new failure mode to watch): if so, update the PR's verify section too, and show the user the new text in the report.
2. **Open each changed repo in VSCode** (`code <repo path>`), with the PR's branch checked out so the GitHub Pull Requests extension shows the PR. Do this only when a PR was just opened, not on every refresh.
3. **Write or refresh the Validation note** of each task worked in this run: call the Skill tool with "validation-note", passing the `/code-review` findings and anything tricky met along the way, and the PR's verify section, so its *How to verify in prod* section says the same. Tell it the user already agreed to the update. A first note is always written; an existing note is refreshed only when this run added behaviour or changed existing behaviour significantly, and minor work (small fixes, renames, refactors, docs or comments) leaves it as it is, which you tell the user. Minor or not, if the work changed what is true in production, section 7 of the note and the PR's verify section still change, together.

When this run was started by `/issue-flow`, follow the stages and approvals its prompt gives instead of asking, and report back to it rather than suggesting next steps.

When review comments arrive on the PRs, tell the user to run `/pr-review` (or `/issue-flow`, when the Issue has a Hub) to work through them. Refer to tasks and PRs by their letters when the Hub has them (`A PROJ-123`, `A OS #18`).
