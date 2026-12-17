---
name: pr-review
description: "Work through the open review comments, from bots and humans, on the PRs of one task or a whole Issue: judge each one and, once the user agrees the plan, fix the valid ones, refresh the Validation notes, push, rerun the bot review only when the fixes call for it, then draft the replies and post them after the user's ok. Runs whole, or one stage at a time under /issue-flow."
disable-model-invocation: true
---

# PR review

Answer the review comments left on a set of PRs. Every comment gets a verdict checked against the code, valid ones get a fix, and every thread gets a reply. The skill stops twice for the user: before writing any code, and before posting any reply.

Call the Skill tool with "issue-vault" for where Issues live and how to find the current one and its task.

## Scope and stages

- **Scope.** By default, the PRs of the task the current branch belongs to. The user or `/issue-flow` may instead name a set of PRs, or "every open PR of the Issue" (from the Hub's task table). Each step below then runs over every PR in scope, and each stop shows all of them in one message, grouped by PR reference (`A OS #18`), with items numbered across the whole message so the user can answer in one reply.
- **Review skill.** The skill that runs the review bots over a PR, named under **Review skill** in `issue-flow`'s `config.local.md` (next to its `SKILL.md`), along with what to do after it posts. Without that file, ask the user which skill it is, or fall back to `/code-review`.
- **Stages.** Run whole, the skill goes from step 1 to step 10. `/issue-flow` has the task's session run it whole, asking the user separately before any new bot review, even when step 7 clearly calls for one. A brief may instead ask for one stage:
  - **Judge**: steps 1 and 2, then return the step 3 tables instead of asking. Change nothing.
  - **Fix**: steps 4 to 6 for the fixes the user agreed to (given in the prompt), then the step 7 decision: return whether each PR needs a new bot review (yes, no, or unsure) and why, without running it.
  - **Reply**: step 9 for the replies the user approved (given in the prompt), then step 10.

  In a stage, do only that stage and report back.

## 1. Gather

- **The PRs in scope and their branches.** Find the current Issue and the task or tasks in scope. Their repos and branches come from the Hub, the Spec frontmatter and the tasks' Validation notes.
- **The PRs.** In each repo, `gh pr list --head <branch> --state open`. A repo with no open PR has nothing to answer.
- **The comments.** For each PR, fetch the review threads, the review summaries and the general PR comments in one query:

  ```shell
  gh api graphql -F owner=<owner> -F name=<repo> -F number=<pr> -f query='
  query($owner: String!, $name: String!, $number: Int!) {
    repository(owner: $owner, name: $name) {
      pullRequest(number: $number) {
        reviewThreads(first: 100) { nodes {
          id isResolved isOutdated path line
          comments(first: 50) { nodes { author { login __typename } body url createdAt } }
        } }
        reviews(first: 50) { nodes { author { login __typename } state body url } }
        comments(first: 100) { nodes { id author { login __typename } body url } }
      }
    }
  }'
  ```

  An author is a bot when `__typename` is `Bot` or the login ends in `[bot]`. Skip resolved threads, threads whose last comment is the user's own (`gh api user --jq .login`) or starts with `[claude]`, empty review summaries, and general comments that are only status noise (CI reports, deploy previews, coverage bots) unless they ask for something.

## 2. Judge

For each comment, read the code it points at on the current branch head (an outdated thread may already be fixed, or may still apply on a moved line) and give it one verdict:

- **Valid**: the code is wrong or worse than it should be, and the comment says how.
- **Partly valid**: there is a real point, but the suggested change is wrong, too broad or misses something.
- **Not valid**: the code is right as it is. Say why, with the line or behaviour that shows it.
- **Question**: the reviewer asks something; the answer is a reply, possibly with a small clarity change.
- **Out of scope**: right, but belongs to another task. Name the task when there is one.

Bot comments get extra scepticism: a bot's claim counts only once the code confirms it. Never accept a comment because of who wrote it, and never reject one for the same reason. When a comment reports a bug you cannot confirm by reading, try to reproduce it; call the Skill tool with "diagnosing-bugs" if it is not obvious.

For every valid or partly valid comment, plan the fix: what changes, in which files, and how it will be tested.

## 3. First stop: agree the plan

Show the user one table per PR, then stop and wait:

| # | Where | Author | Verdict | Reason | Proposed fix |
| --- | --- | --- | --- | --- | --- |
| 1 | `src/orders.ts:42` | reviewer-bot | Valid | ... | ... |

Ask one question: go ahead with these fixes? The user may change verdicts, drop fixes or ask for different ones. Write no code until they agree, and then only what they agreed to. Their yes covers everything up to the second stop: the fixes, the commits, the Validation note refresh, the push and, when step 7 clearly calls for it, the bot review.

## 4. Fix

Work the agreed fixes on the branches in scope, one PR at a time, upstream PRs first (a stacked base before what stacks on it):

- Use `/tdd` where the fix lands at a seam that already has tests or was agreed; call the Skill tool with "tdd". A reported bug gets a test that fails before the fix.
- Run typechecking and the affected test files as you go, and the full suite once at the end.
- One commit per comment, or per group of comments that are the same change. The commit message names what was fixed, not the reviewer.

## 5. Refresh the Validation notes

Refresh a task's Validation note only when its fixes add behaviour or change existing behaviour significantly. Minor fixes (small corrections, renames, refactors, wording, logging, docs or comments) leave the note as it is; say so in the report, with the reason.

**Prod verification, regardless of size.** Even a fix too small for new scenarios can change what is true in production: a different log line or field, a renamed resource, a new ordering dependency on another PR's deploy, a new failure to watch. For every fix, decide whether the PR's verify section (heading in `issue-flow`'s `config.local.md`) and the Validation note's *How to verify in prod* section are still right. If not, plan the change at the first stop (it is part of the plan the user agrees to), then edit the PR body's verify section (replace only that section, keep the rest of the body) and have `validation-note` update section 7 in the same run, so the two never drift apart. A comment that is answered without a code change can still show the verify section was unclear: fix the text then too.

For each task that qualifies for new scenarios, call the Skill tool with "validation-note". Tell it the user already agreed to the update, and pass it the comments handled in this run: each one's link, verdict, and the commit that addressed it (or why nothing changed). They belong in *Needs a human look*. Tell it which fixes changed behaviour, so it adds scenarios for those only, and which changed the prod verification, so it updates section 7. Relay what it reports: new scenarios, and existing ones to rerun as written.

## 6. Push

Push each branch that got commits, upstream first. If the push is rejected because the remote moved, stop and tell the user; never force-push.

## 7. Rerun the bot review only when needed

Decide, per PR, whether the fixes change enough to need the bots to look again. Rerun the review skill when a fix:

- changes behaviour: logic, control flow, error handling, data written or returned, a contract another PR or service consumes;
- adds code the bots have not seen in a meaningful way (a new function, branch, query or dependency);
- touches anything security-sensitive (auth, permissions, input validation, secrets).

Skip it when every fix is a rename, a comment or doc change, a log message, formatting, a test-only change, or a small change that applies the reviewer's own suggestion as written. When you are unsure whether a PR needs a rerun, do not decide alone: ask the user, naming the fixes in doubt and why, and run it only on a yes.

When a rerun is needed, run the review skill on the pushed head and follow what the config says to do after it posts. Its findings go through the same judgement as step 2; fix the ones the user accepts during the run as in steps 4 to 6, which pushes again. Do not rerun it on those follow-up fixes unless they match the list above.

Either way, say in the report which PRs were rerun and why, and which were not and why.

## 8. Second stop: agree the replies

Draft a reply for every comment from step 1, in the language the comment was written in:

- **Fixed**: what changed and the commit (`Fixed in abc1234: ...`).
- **Partly valid**: what was taken, what was not, and why.
- **Not valid**: why the code stays as it is, pointing at the line or behaviour. Polite and short; no thanks-for-the-review filler.
- **Question**: the answer.
- **Out of scope**: where it will be handled.

Every reply starts with `[claude]`, so the user's own comments and Claude's are easy to tell apart. A reply that only makes a minor, non-blocking point (a nitpick the reviewer can take or leave) starts with `[claude] Nit:` instead.

Show the user, per PR, the commits pushed, the bot review decision, and each comment with its drafted reply. Ask one question: post these replies? They may edit any reply. Post nothing without a yes.

## 9. Reply

On a yes:

1. Reply in each review thread:

   ```shell
   gh api graphql -f query='mutation($id: ID!, $body: String!) {
     addPullRequestReviewThreadReply(input: { pullRequestReviewThreadId: $id, body: $body }) { comment { url } }
   }' -f id=<thread id> -f body=<reply>
   ```

   A review summary or a general comment gets a general PR comment that quotes the line it answers: `gh pr comment <pr> --body <reply>`.
2. Resolve the threads opened by a bot after replying (`resolveReviewThread(input: { threadId: $id })`). Leave threads opened by a human open, for the reviewer to resolve.

## 10. Report

Per PR: the commits pushed, whether the bot review was rerun and why, each comment with its verdict and the link to the reply, the threads resolved, what the Validation note refresh reported (new scenarios, and existing scenarios to rerun as written), or that the note was left as it is because the fixes were minor, and whether the verify section in the PR body and section 7 of the note changed (and why), or that neither needed to.
