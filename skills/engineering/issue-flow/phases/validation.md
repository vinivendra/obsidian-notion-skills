# Validation

The user checks by hand, from the task's Validation note, that the core of the implementation is sound. It need not be perfect or finished; it must be right in shape before reviews spend money on it.

## The orchestrator's part

- Do not run the scenarios and do not tick anything. The checkboxes belong to the user.
- When the user reports results, record them: problems become fix work for the task (a follow-up to the task's subagent with the `implement` job, scoped to the fix, then a Validation note refresh if the fix changes behaviour significantly); a pass moves the task on.
- If the user asks for help with one scenario (setup failing, unclear output), hand it to a subagent, for that scenario only.

## Done when

The user says the task is validated. Set its phase to `Bot reviews`, log it, and check whether this completes a review wave (see [reviews.md](./reviews.md)).
