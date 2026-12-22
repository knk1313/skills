---
name: "create-skills"
description: "スキルを新しく作る、直して版を上げる、リポジトリに載せて配布するときに、skill-creatorより先に使う入口。「スキル作って」「これをスキルにして」「このスキル直して」「このスキルどこに置く？」「スキルをリリースして」「カタログに載せて」「スキルのリポジトリがそろっているか見て」と言われたら使う。knk1313/skillsに内包するか個別リポジトリにするかを決め、中身を今の会話に寄せず汎用的に保ち、版の付け方とClaude Code・アプリへの配布を同じ形にそろえる。本文の書き方と評価はskill-creatorに任せ、このスキルはその前後を受け持つ。"
---

# create-skills

One entry point for skill work, so that placement, versioning, and distribution end the same way every time.

The goal is not "SKILL.md is written" but **the latest version reaches the places where it is used** (Claude Code and the Claude apps). The most common failure is a finished skill that stays on one machine or in one app and never enters the catalog, so treat placement as part of the job.

Reply to the user in the user's language, whatever language these instructions are in.

## Pick the job first

| Request | Path |
| --- | --- |
| Create a new skill | Steps 1–7 |
| Revise an existing skill | Find where it lives now, then 3 → 5 → 6 → 7 |
| Publish a skill that exists but is not in the catalog | 2 → 3 (review only) → 4 → 5 → 6 → 7 |
| Audit whether repositories are consistent | 5 only. Return a table and ask before fixing |

Each time, read the current rules in the `knk1313/skills` README (「スキルを足すとき」 and 「版の管理」) and check for open PRs that change them. If they disagree with this skill, do not silently pick one: state the difference and let the user decide.

## 1. Decide before writing

Fill in what the conversation already answers. Ask only about what remains open.

- Goal: who, in what situation, gets what benefit. Derive it from the need, not the literal wording
- Triggers: at least three phrasings the user would really type
- Output: what is returned, in what form, when the job is done
- Where it runs: Claude Code, the apps, or both

Recommend not making a skill when one of these applies:

- It is needed once → just do the task
- It should affect every conversation → personal preferences or CLAUDE.md
- It must happen every time without fail → a hook or CI, because prose cannot guarantee it
- A similar skill exists → extend that one. When two skills share triggers, which one runs is unpredictable

## 2. Choose where it lives

Go down the table and take the first match. Tell the user the place and the reason in one sentence, then continue.

| # | Condition | Place |
| --- | --- | --- |
| 1 | It is useless once client, employer, or personal information is removed | Do not publish. Install it directly in the app, or use a private repository |
| 2 | It serves the development flow in Claude Code (PRs, reviews, handing over designs) | `skills/` in `knk1313/harness` |
| 3 | It installs packages at run time, needs its own CI, needs a build before each use, or is released often on its own schedule | Its own repository, `knk1313/<skill-name>` |
| 4 | None of the above (SKILL.md only, scripts that use only the standard library, or prebuilt scripts that need no install when used) | `plugins/<skill-name>/` in `knk1313/skills` |

- **When unsure, choose 4.** Every separate repository adds its own CI, README, and releases to maintain. Moving from 4 to 3 later only swaps `source` in the catalog and keeps the name
- Do not decide by line or file count. What matters is whether using it installs anything and whether it needs its own release history
- For 3 and 4, **always list it in the catalog** (`marketplace.json` and the README of `knk1313/skills`). An unlisted skill cannot be found and is missing from the bundled zips. For 2, the single `harness` entry in `marketplace.json` is enough, but add a row for the skill to the 「開発系」 table of the README

## 3. Write the content

Delegate drafting, trial runs, and trigger tuning to `skill-creator`, and pass it the rules in this section. If it is unavailable, write SKILL.md yourself and run two or three realistic requests through it.

### Language: instructions in English, Japanese where it does work

People do not read SKILL.md or `references/`; only the AI does. Write the **instructions** there in English: steps, rules, reasons, conditions.

Keep these in Japanese inside those same files:

- **`description`, all of it**: it has to react to requests typed in Japanese, such as 「ご飯どこ行こう」
- **Japanese that goes into the output**: sample sentences and phrasings for emails or chat messages, heading templates, fixed output text, and good/bad examples of notation rules. Translating them breaks the output
- Names of Japanese headings, files, or settings being referred to

So in a skill about writing Japanese, such as `slack-message-writing`, `business-email-writing`, or `docs-rules`, only the instructions around the samples become English. When converting one, compare before and after and confirm that every Japanese sample, template, and rule example is unchanged.

Files people read stay in Japanese: README, the catalog summary, `plugin.json`'s `description`, release notes, PRs. Code comments follow the repository's own convention.

An English skill can pull the output into English, so state the output language in SKILL.md. Convert an existing Japanese skill when it is being revised anyway, not all in one sweep unless asked.

### Generality: do not copy the conversation into the skill

A skill is usually requested right after one specific task, so that task's subject, tools, and wording leak into the use cases and examples. The next reader then takes the example as the scope: the skill fires only on similar topics, or bends other topics toward it. The conversation is one sample of the need, not its definition.

1. Sort what the conversation contains:
   - **Standing**: true whenever the skill runs, such as the purpose, the steps, and preferences the user stated as lasting. Keep it
   - **Incidental**: true only this time, such as the subject, names, numbers, dates, the tool that happened to be open, and what was fixed along the way. Leave it out
   - **Unclear**: if guessing wrong would change the scope, ask one short question. Otherwise choose the general reading and tell the user
2. State each rule as a principle with its reason first. Add an example only where the rule is easily misread without one
3. When examples are needed, use two or more from clearly different fields, and do not use the originating task as one of them. If only one fits, mark the variable parts as `<placeholder>`
4. In `description`, give kinds of request plus varied Japanese phrasings, not only the sentence the user typed this time
5. Do not over-generalize either. If the skill is meant for one field or one tool, keep that scope and say so

Then check the draft against these questions:

- Would someone who never saw this conversation understand every example and see why it is there?
- Pick a request from an unrelated field that is still in scope. Do the steps work without rewording?
- Remove all the examples. Do the rules still say what to do?

Include at least one request from a different field than the originating task in the trial runs. Testing only with the original task hides this problem.

### Ready to distribute

- `name` equals the folder name: lowercase letters, digits, hyphens, up to 64 characters, without `claude` or `anthropic`
- `description` says when to use the skill, up to 1,024 characters. If a similar skill exists, say which one to use when
- If it relies on something only the user's environment has (memory files, a particular folder, another skill), write **what to do when that is missing**. For a required skill, include a line that tells the user how to install it
- It becomes public. Leave out real names, email addresses, client names, keys, and verbatim quotes from conversations. Refer to the owner as `knk1313`
- Put long material in `references/` and deterministic work in `scripts/`, and say in SKILL.md at which step to read or run each

## 4. Place it

`scripts/skill_repo.py` creates the standard files and registers the skill (Python 3.9+, standard library only). Use it, because editing by hand tends to miss one of `marketplace.json`, the README, or `plugin.json`. `--summary` is shown to people in the catalog, so write one Japanese sentence of the form 「〜するスキル」.

```bash
# Case 4: put it inside the skills repository
python3 scripts/skill_repo.py add-plugin --catalog <path-to-skills-repo> --skill <skill-folder> \
  --category research|productivity|development --summary "<Japanese sentence>"

# Case 3: create a separate repository, then list it in the catalog
python3 scripts/skill_repo.py new-repo --dest <new-folder> --skill <skill-folder> --summary "<Japanese sentence>"
python3 scripts/skill_repo.py register --catalog <path-to-skills-repo> --repo knk1313/<skill-name> \
  --category research|productivity|development --summary "<Japanese sentence>"
```

- For a separate repository, add AGENTS.md, CLAUDE.md, and the issue and PR templates with `/harness:setup`, and fill in 「使い方」 in the README
- For harness, put the folder in `skills/<skill-name>/`, bump the version in harness's `plugin.json`, and update its README. Put a subagent that the skill calls in `agents/` of harness, so that nothing has to be prepared by hand
- Register a separate repository only after its first Release exists. Registered earlier, it is missing from the bundled zips

## 5. Check it

```bash
python3 scripts/skill_repo.py check <repo-path> [<repo-path> ...]
```

It checks names, descriptions, versions, agreement between the catalog and the README, traces of information that must not be public, and **content that changed without a version bump**. The version check reads git history, so in a shallow clone fetch the history first (`git fetch --unshallow`).

Fix every `NG` before continuing. A `注意` (warning) may stay if it is intentional; tell the user why. Also run `claude plugin validate .` when available. The script cannot judge language or generality, so review those against step 3 yourself.

## 6. Bump the version and ship

**`version` in `plugin.json` is the only source of the version.** Bump it in the same PR as the content change. For `plugins/` and separate repositories, packaging runs automatically after the merge; do not tag a skill's version by hand.

| Digit | Change |
| --- | --- |
| X | Users must change something to keep working: a renamed skill, a new requirement, an incompatible output format or argument |
| Y | It can do more, or triggers in more situations |
| Z | Fixes, wording, translation of the instructions, updated internal packages |

- Start at `0.1.0`. Until `1.0.0`, an incompatible change may use Y
- Do not bump for changes only to the README, tests, or CI, because what users receive is unchanged

Commit, push, and open PRs only when the user asks. When asked, follow the repository's PR template (use the `create-pr` skill if present).

Read `references/release.md` for verifying delivery after the merge, migrating a repository, renaming or retiring a skill, and diagnosing an update that does not arrive.

## 7. Report

1. The place and the reason, in one sentence
2. The version (before → after) and what changes for users
3. What was generalized: the incidental details left out, and any scope choice the user may want to overturn
4. The check result, with the reason for each remaining `注意`
5. What the user must do by hand, such as merging the PR or uploading the zip to the app again

"Written", "PR opened", "merged", "Release created", and "installed in the app" are separate stages. Report only the stage you confirmed.
