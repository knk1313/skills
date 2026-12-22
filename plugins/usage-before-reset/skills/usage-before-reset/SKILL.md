---
name: "usage-before-reset"
description: "Claudeの週間上限のリセット前に、残った使用量で開いているIssueや溜まった案を片付けるときに使う。「使用量が余ってる」「リセット前に何か回して」と言われたときに使う。"
---

# Using up the allowance before the reset

Steps for turning the usage left over before the weekly limit resets into work that is sure to be useful later. The goal is not to use everything up but to **leave results that are finished before the reset and can be reviewed**.

## 1. Find out how much usage and time are left

- Claude cannot see the remaining usage. Ask the user for the number on the usage screen of claude.ai or from `/usage` in Claude Code. If it is unknown, assume half is left, go on, and say so
- Ask the user when the reset is, or use memory if it is there. Work out the time left until the reset, and start no new work within 30 minutes of it

## 2. Collect candidates

Collect in this order.

1. Open issues in the user's repositories. Confirm the account with `gh api user --jq .login`, and list them with `gh search issues --owner <account> --state open --limit 100`. Also take the labels, the last update, and the length of the body
2. Open PRs that are waiting for review or for fixes
3. Ideas the user said in conversation they wanted to do later (those in memory)

## 3. Choose

Look at each candidate in these three ways, and choose from the top.

- **Is it a size that can be finished**: does one task end within one to two hours. If not, cut out only the design or only the investigation for this time
- **Can it be checked**: prefer what can be confirmed by tests or a build, or judged in review
- **Will it pay off later**: put bugs and improvements in tools the user uses every day ahead of new experiments

Show the chosen list (task, repository, model in charge, estimated time) to the user once, and ask whether to go ahead. If the user is away, go ahead only with low-risk work (adding tests, documentation, small fixes).

## 4. Run

- Split the models: a higher-tier model for design and review, a lighter model for implementation. If the user has decided how to split models, follow that. Use the heaviest top-tier model only for hard design
- Run independent tasks in parallel with subagents. Do not run in parallel tasks that touch the same file in the same repository
- Cut a branch for each task, and stop at creating the PR. **Do not merge into main**
- If the user has rules for writing on GitHub (how names are written, and so on), follow them

## 5. Report

Before the reset, summarize in this form, in the user's language.

- Finished: links to the PRs, and what was checked
- In progress: how far it got, and what to do next
- Dropped: the reason (too large, spec not decided, and so on)

Leave it so that the user can look later and decide whether to merge.
