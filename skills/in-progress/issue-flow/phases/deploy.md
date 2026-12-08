# Merge and deploy

Merging a PR deploys it. The user then checks it in production, so every PR's production checks are gathered in one place.

## Steps

1. **Collect.** When a task's PRs are merged, a mechanical worker (`sonnet`, `low`) copies each PR's verify section (heading named in the config) into `Deploy.md`: one section per task, headed with the letter and code, one checkbox per check, each line keeping its PR reference. Link `Deploy.md` from the Hub.
2. **Publish.** The same worker adds the checklist to the Notion Story's body, with the Notion write tool named in the config, under the heading the config names (create it once, then add to it). Show the user the text first if the Story's layout in the config asks for that.
3. **Hand over to the user.** Add "check <letter> in prod" under **Waiting on you**, colour the prod box `ready`.

The checkboxes belong to the user, in the vault and in Notion. Never tick them.

## Done when

The user says the checks are done. Delete the task's last boxes from the diagram. When every task is done and the end-to-end check passed, set the Hub's phase to `Done`.
