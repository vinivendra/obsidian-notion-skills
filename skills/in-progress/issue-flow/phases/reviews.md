# Reviews (bot and human)

Each review run is expensive, so this is where orchestration matters most: review each PR as few times as possible, and never review code that other open work can still change.

Keep the detail in `Reviews.md` (create it and link it from the Hub): one section per PR, headed with its reference (`## B OS #18`), holding each round's head SHA, findings, decisions and replies. The session working on a PR writes that PR's section. The Hub only says what waits.

## Waves

A **wave** is a set of PRs reviewed together. Plan waves from the Hub's diagram:

- A PR is **ready for review** when its task is validated, its own fixes are done, its body has the verify section, and every PR upstream of it (its stacked base, any PR whose contract it consumes) is already sealed or merged.
- PRs that share a contract, or stack on each other with nothing to review in between, go in the **same wave**, so a fix in one is seen before the other is sealed.
- A PR with no ties is a wave of its own.
- With two PRs or fewer in the whole Issue, skip waves: one PR at a time.

Record each wave in the Hub's **Decisions** when it is formed.

## Bot reviews

The review skill (named in the config) runs the bots over a PR and seals it with an approving comment on its head.

1. **Ask first.** Name the wave's PRs and how many review runs that is. Run nothing without a yes.
2. **Run.** The task's session follows the review skill for its PR, one PR at a time, upstream first. The brief names the exact base to review against. The session asks the user about the findings itself; point the user there with a short recommendation per finding.
3. **Fixes.** The same session makes the accepted fixes. A fix that changes what is true in production also updates the PR's verify section and the Validation note's *How to verify in prod* section, together. A fix that would change a PR outside this wave, or one already sealed, is a pause: the session reports it before making it.
4. **Re-run only when needed.** A PR needs another review run only when its head changed after its seal. The session asks the user before each one. The aim is one sealing run per PR, on its final head.
5. **Ready.** When every PR of the wave is sealed on its current head, ask the user whether they can leave draft; on a yes, a subagent (`sonnet`, `low`) marks them ready for review. Set their tasks' phase to `Human reviews`.

## Human reviews

Check for comments only when the user asks ("check reviews"). Never poll.

1. **Gather.** One subagent (`sonnet`, `low`) lists the open PRs of the Issue with new comments: how many, from whom. It judges and changes nothing.
2. **Work through them.** Each of those PRs goes to its task's session, in dependency order, to follow `pr-review` from start to end. The user agrees the plan and the replies there.
3. **Bot reviews stay behind the gate.** The session asks the user, there, before any new bot review, even one `pr-review` finds clearly needed; the brief says so. A PR that needs none goes back to humans without a new run.
4. **Replies.** Each starts with `[claude]` (`[claude] Nit:` for a minor, non-blocking point), and none is posted without the user's ok. Only bot threads are resolved.

## Done when

A PR is approved by its human reviewers and merged. Its task moves to `Deploy` once all its PRs are merged.
