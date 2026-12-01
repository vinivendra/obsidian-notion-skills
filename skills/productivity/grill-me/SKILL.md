---
name: grill-me
description: A relentless interview to sharpen a plan or design.
disable-model-invocation: true
---

Call the Skill tool with "grilling".

## Record the session in `Grilling.md`

Keep the outcome of the session in `Exploration/Grilling.md`, inside the current Issue's folder. Call the Skill tool with "issue-vault" for where Issues live and how to find the current one. If the user says the grilling is not about an Issue, skip the file.

- **Before the first round**, check whether `Grilling.md` already exists. If it does, read it and pick up where it left off: its settled decisions are settled, its open questions are the starting frontier.
- **After every round the user answers**, update the file so it reflects the current state of the design tree, not a transcript of the conversation. When a later answer overturns an earlier decision, rewrite that decision in place instead of appending a contradiction.
- **When the session ends**, make a last pass so the file matches the shared understanding the user confirmed.

Structure it like so:

```markdown
# Grilling

## Decisions

- **<question title>**: <what was decided>. <why, in the user's words where they gave a reason>

## Facts found

- <fact a sub-agent or lookup established, and where it came from>

## Open questions

- **<question title>**: <what is still undecided, and what it is waiting on>
```

`/to-spec` reads this file, so write each decision so it stands on its own without the conversation around it.

`Grilling.md` stays local even after the Issue has moved to Notion. If the Issue is Notion-owned (issue-vault explains how to tell), grill against the Story and its tasks in Notion rather than the frozen local files, and when the session ends tell the user that `/to-spec` or `/to-tickets` will carry the new decisions into Notion.
