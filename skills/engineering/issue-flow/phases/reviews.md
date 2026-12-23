# Reviews (bot and human)

Each review run is expensive, so this is where orchestration matters most: review each PR as few times as possible, and never review code that other open work can still change.

Keep the detail in `Reviews.md` (create it and link it from the Hub): one section per PR, headed with its reference (`## B OS #18`), holding each round's head SHA, findings, decisions and replies. Record the findings and the user's answers there yourself, or have the PR's subagent write its section. The Hub only says what waits.

## Waves

A **wave** is a set of PRs reviewed together. Plan waves from the Hub's diagram:

- A PR is **ready for review** when its task is validated, its own fixes are done, its body has the verify section, and every PR upstream of it (its stacked base, any PR whose contract it consumes) is already sealed or merged.
- PRs that share a contract, or stack on each other with nothing to review in between, go in the **same wave**, so a fix in one is seen before the other is sealed.
- A PR with no ties is a wave of its own.
- With two PRs or fewer in the whole Issue, skip waves: one PR at a time.

Record each wave in the Hub's **Decisions** when it is formed.

## Bot reviews

The review skill (named in the config) runs the bots over a PR and seals it with an approving comment on its head.

1. **Ask first.** Name the wave's PRs and how many review runs that is. Run nothing without a yes. Then handle the review skill's updates as the config says, before the first run.
2. **Run, without the grilling.** One subagent per PR, one at a time, upstream first, each following the review skill up to the point where it would ask the dev about findings. The brief names the exact base to review against. It stops there and returns the findings, numbered, with its own recommendation for each.
3. **Batch the decisions.** Send the user one message with every PR's findings grouped by PR reference, each answerable by number (accept, reject, change). Record the answers in `Reviews.md`.
4. **Finish each run.** Resume each subagent (`SendMessage`) with the user's answers so the review skill can seal and record the run.
5. **Fixes.** Accepted findings become fix work: the same subagent per PR (or a fresh one, `opus`, `medium`), in the wave's order, upstream first. A fix that changes what is true in production also updates the PR's verify section and the Validation note's *How to verify in prod* section, together. A fix that would change a PR outside this wave, or one already sealed, is a pause: the subagent reports it before making it.
6. **Re-run only when needed.** A PR needs another review run only when its head changed after its seal. Ask first, as in step 1. The aim is one sealing run per PR, on its final head.
7. **Walkthrough.** Before asking about leaving draft, offer a `pr-artifact` for each PR whose behaviour is hard to picture from the diff; for a small or mechanical one, say it needs none. On a yes, one subagent (`opus`, `medium`) follows `pr-artifact` up to the point of publishing and returns the page. Show it to the user, and resume the subagent to publish on their OK.
8. **Ready.** When every PR of the wave is sealed on its current head, ask the user whether they can leave draft; on a yes, a subagent (`sonnet`, `low`) marks them ready for review. Set their tasks' phase to `Human reviews`.

## Human reviews

Check for comments only when the user asks ("check reviews"). Never poll.

1. **Gather and judge.** One subagent (`opus`, `medium`) follows `pr-review`'s Judge stage over every open PR of the Issue that has new comments, and returns one verdict table per PR. It changes nothing.
2. **Batch the decisions.** One message to the user: every PR's table, each comment answerable by number, with the drafted fix for valid ones.
3. **Fix.** Subagents follow `pr-review`'s Fix stage, one PR at a time, in dependency order: fix, refresh the Validation note only if the fixes add or significantly change behaviour, push, and say whether the fixes need a new bot review and why. Each also says whether the fix changes what is true in production; if it does, it updates the PR body's verify section and the Validation note's *How to verify in prod* section together, and reports both edits.
4. **Re-review only when needed.** Plan a bot review, as in *Bot reviews* above (asking first), only for the PRs whose subagent said the fixes need one; for a PR it was unsure about, give the user its reasons and let them decide. The others go back to humans without a new run.
5. **Artifact.** When the pushed fixes moved the head of a PR that has a published walkthrough, a subagent (`opus`, `medium`) follows `pr-artifact`'s *Update on new commits*, and publishes on the user's OK. Do the same after any rebase.
6. **Reply.** Draft every reply, each starting with `[claude]` (`[claude] Nit:` for a minor, non-blocking point), and show them together. Post nothing without the user's ok; then a subagent (`sonnet`, `low`) follows `pr-review`'s Reply stage (reply, resolve bot threads only).

## Done when

A PR is approved by its human reviewers and merged. Its task moves to `Deploy` once all its PRs are merged.
