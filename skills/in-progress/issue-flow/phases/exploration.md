# Exploration

Goal: understand the problem fully (code, logs, data, the people involved) and arrive at a proposal worth presenting at Planning.

## Steps

1. **Create the Hub** if it does not exist, with **Phase** `Exploration`, a **Next** line, and **Files** pointing at `Exploration/`.
2. **Frame the questions.** From the `ℹ️` note and the Notion Story, list what is unknown. Show the list to the user and agree which ones to chase first.
3. **Chase them with subagents.** One per independent question (`opus`, `medium`; ask first, per the cost gate). Each writes its findings to a file in `Exploration/` and returns a five-line summary with the file's name. Questions that depend on another's answer wait for it.
4. **Grill.** When the facts are in, settle the design with the user in a session of its own, which calls the Skill tool with "grilling" and writes the decisions to `Exploration/Grilling.md`.
5. **Plan.** The same session condenses the outcome into `Exploration/Plan.md`: the problem, the evidence, the proposal, the open questions for the team.

## Done when

`Plan.md` states a proposal the user is ready to present. Set the Hub's phase to `Planning` and **Next** to preparing the planning material.
