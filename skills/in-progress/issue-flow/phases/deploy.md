# Merge and deploy

Merging a PR deploys it to production automatically, so there is no separate deploy step: never plan one, add a box for one or ask the user to deploy. The only exceptions are the repos the config lists under **Deploy on merge** as released separately; for those, the production checks wait on that release, done the way the config says. The user then checks the change in production, so every PR's production checks are gathered in one place.

## Steps

1. **Collect.** When a task's PRs are merged, a mechanical worker (`sonnet`, `low`) copies each PR's verify section (heading named in the config) into `Deploy.md`: one section per task, headed with the letter and code, one checkbox per check, each line keeping its PR reference. Link each task's Validation note, whose last section (*How to verify in prod*) holds the commands and setup for the same checks. Link `Deploy.md` from the Hub. If the PR text and that section differ, the PR text wins: fix the note before handing over.
2. **Publish.** The same worker adds the checklist to the Notion Story's body, with the Notion write tool named in the config, under the heading the config names (create it once, then add to it). Show the user the text first if the Story's layout in the config asks for that.
3. **Hand over to the user.** Add "check <letter> in prod" under **Waiting on you**, colour the prod box `ready` once it has no arrow coming in. For a PR in a repo released separately, the prod box stays `people` (or whatever the config says) until the release is out.

The checkboxes belong to the user, in the vault and in Notion. Never tick them.

## Done when

The user says the checks are done. Delete the task's last boxes from the diagram. When every task is done and the end-to-end check passed, set the Hub's phase to `Done`.
