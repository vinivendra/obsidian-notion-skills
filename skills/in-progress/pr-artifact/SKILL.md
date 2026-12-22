---
name: pr-artifact
description: "Interactive walkthrough of a pull request: one dark HTML page that steps through the behaviour before and after the change, maps the architecture when several components are involved, and tours the code; kept in the vault and published as a GitHub Pull Request Artifact. Use when the user wants an artifact, walkthrough or visual explanation of a PR, when a published one has to follow new commits, or when another skill needs one (github-review, issue-flow). Not for the PR body, screenshots or videos."
argument-hint: "[PR link or number] [update]"
---

# PR artifact

A **walkthrough** is one page a reviewer explores instead of reading a long explanation: a simulator that steps through the behaviour before and after the PR, then a short tour of the code that causes it. When the change crosses several components, it also carries an **architecture map** and **sequence diagrams**. It complements the PR body, so whatever the body already says well stays out: test results, coverage, risk.

There is one page per PR, never one per section: reviewers open one link, and one thing is republished on new commits.

The page is generated. You write a JSON spec (format: [SPEC.md](./SPEC.md)); [scripts/build.py](./scripts/build.py) turns it into the HTML and copies the code excerpts from the commit itself.

## Where it lives

Call the Skill tool with "issue-vault" to find the vault. Keep the `.json` and the `.html` side by side:

- **A PR of one of the user's Issues:** `Issues/<N> - <Issue name>/Artifacts/<task> - <artifact name>.json`, where `<task>` is the task's letter or name in the Hub.
- **Someone else's PR under review:** `Reviews/Artifacts/<name of the review's note> - <artifact name>.json`.
- **Neither:** ask the user where to keep it.

`<artifact name>` is the name it is published under: a few lowercase words with hyphens that say what the page explains (`retry-after-timeout`). A published artifact cannot be renamed, so it stays the same across updates. GitHub records which commit each version was published for, so the vault does not repeat it.

## 1. Look for one first

```bash
gh pr-artifact list <PR> -R <owner>/<repo> --commit all
gh pr-artifact view <PR> <number> -R <owner>/<repo> --json body --jq .body
```

If the extension is missing, ask before running `gh extension install github/gh-pr-artifact`. If the listing fails, say so: a failed listing is not an empty PR.

An existing artifact counts when it explains what this PR changes. If it does, use it: give its link, and say which commits came after the one it is tied to. If it is the user's own and out of date, go to *Update*. Otherwise build one.

## 2. Understand the change

Read the PR body, the whole diff, the changed files at the head commit and the tests. Then name the one thing a reviewer would find hardest to picture. That is what the simulator shows. Good subjects: what happens over time, who calls whom, which state a record is in, what the customer sees.

Scale to the PR. Three to seven cases and two to five steps each is plenty; five code stops is usual. Add the optional sections only when the PR earns them:

- **Architecture map**: the change crosses three or more components (services, queues, databases, packages with a contract between them). Show the ones that take part and their direct neighbours, and mark what is new, changed or removed.
- **Sequence diagram**: the order of calls between components is the point, such as retries, events or callbacks. One per flow worth explaining, normally one or two.

When the behaviour does not change in steps (a rename, a config change), leave the simulator out and keep the before/after strip and the tour. When even that would only repeat the diff, tell the user the PR does not need one.

## 3. Write the spec and build

```bash
python3 <skill-dir>/scripts/build.py "<spec>.json" --clone <local clone>
```

Without a clone, leave `--clone` out and it reads through `gh`. Fetch first, so the clone has the head commit.

- **Every step carries its evidence**: the test that shows it, what was run, or "from code reading". Claims come from code read in this session. Where the code contradicts the PR body, tell the user and leave the contradiction visible.
- **Side by side only where they differ.** Use `same` for the steps that do not change, so the differences stand out.
- **Tour in domain order**, starting where the flow starts. Each stop says why the code is that way. Name the files a reviewer can skip.
- **Closing**: only what must happen before the merge or the release. Leave it out of date-prone states such as "CI is running".
- **Language**: the PR body's. For a review the user is doing, the language they work in.
- **Synthetic data only**: no customer data, tokens, internal hosts, local paths or vault notes. The page may end up on GitHub.

### The private review section

`review` lists the concerns of whoever is reviewing. It exists for one use: `github-review`, on someone else's PR. Never put one on the user's own PR, where the review bots' comment and the PR body already do that job. It is private to the user: a normal build shows it, and a `--public` build leaves it out.

**Explain each concern, do not just state it.** The reader has not read the code and wants to understand, not to look things up. Write one or two paragraphs in plain language: first the context (what this part of the system does, for whom, and what the PR changes there), then the concern (what could go wrong, in which situation, and what the customer or the team would notice). Stay at the level of behaviour and business rules; name code only where it helps to find the place, since the excerpt is right below. If you are not sure it is a problem, say what would settle it.

Keep the concerns in that section only, since every other section can be published.

## 4. Check it

Serve the `.html`'s folder on `127.0.0.1` (a free port) and open it in the browser tool. Done when:

- every case and step was opened, at about 1200 px and at 375 px, with no sideways page scroll;
- every component of the map was clicked, and no label in a diagram is cut or hard to read;
- "See code stop" jumps to its stop, and the arrow keys move between steps;
- you looked at a screenshot, and read every sentence once against the code.

Stop the server you started. Then show the `.html` to the user, rendered (`SendUserFile`), with one line on where to start.

## 5. Publish

Publishing is visible to every reviewer who has the preview on. Do it only on the user's OK for this PR, and never on someone else's PR unless the user asks for exactly that.

Always publish the `.public.html` that a `--public` build writes, then delete that file: it can be built again at any time.

```bash
python3 <skill-dir>/scripts/build.py "<spec>.json" --clone <clone> --public
gh pr-artifact publish <PR> -R <owner>/<repo> --name <artifact name> --commit <full SHA of the spec> --body-file "<spec>.public.html"
gh pr-artifact list <PR> -R <owner>/<repo> --json name,number,commitOid,url
```

Confirm that the PR head is still the spec's commit first. The same name updates the user's artifact and keeps its history. On the first publish, add this line at the very top of the PR body, in the body's language, followed by a blank line, and keep the rest word for word:

> **Interactive walkthrough:** [`<artifact name>`](<artifact url>), in this PR's Artifacts tab, <what it shows, in a few words>. To see the tab, turn on "Pull Request Artifacts" under your profile picture > Feature preview ([GitHub docs](https://docs.github.com/pull-requests/how-tos/review-pull-requests/adding-artifacts-to-a-pull-request)).

An OK to publish covers that line too, if you showed it when asking. You usually cannot see the page on GitHub, so ask the user to look once.

## Update on new commits

An artifact stays tied to its commit, so a push or a rebase leaves it behind.

1. Read what changed: `git range-diff <base>...<old SHA> <new base>...<new SHA>`, or the diff between the two when nothing was rebased.
2. Move the spec: `build.py "<spec>.json" --clone <clone> --move-to <new SHA>`. It shifts every excerpt whose text is the same, and marks the others `"redo"`: set their lines, check their text, remove the mark, and build again.
3. Correct every case, step and sentence the new commits made untrue. A pure rebase usually needs none.
4. Check (step 4), show the user what changed, and publish on their OK.

## What GitHub allows inside

Observed in December 2026, during the public preview; check again if something looks wrong. HTML artifacts run in a sandboxed frame: `<script>` is blocked, and so are network requests, web fonts and plain `#anchor` links. Radio inputs with CSS and inline `onclick` work, which is what the generator uses; it draws the diagrams as SVG when it builds the page, since libraries such as Mermaid or ELK.js cannot run there. Links to GitHub may not open, so the page prints the path and lines beside each one. Change the look in [scripts/style.css](./scripts/style.css), never in a built page.
