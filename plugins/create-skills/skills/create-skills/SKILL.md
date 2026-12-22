---
name: "create-skills"
description: "スキルを新しく作る、直して版を上げる、リポジトリに載せて配布するときに、skill-creatorより先に使う入口。「スキル作って」「これをスキルにして」「このスキル直して」「このスキルどこに置く？」「スキルをリリースして」「カタログに載せて」「スキルのリポジトリがそろっているか見て」と言われたら使う。knk1313/skillsに内包するか個別リポジトリにするかを決め、中身を今の会話に寄せず汎用的に保ち、版の付け方とClaude Code・アプリへの配布を同じ形にそろえる。本文の書き方と評価はskill-creatorに任せ、このスキルはその前後を受け持つ。"
---

# create-skills

The goal is not "SKILL.md is written" but **the latest version reaches the places where it is used** (Claude Code and the Claude apps). A skill that never enters the catalog is not finished.

Reply to the user in the user's language.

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

- **When unsure, choose 4.** A separate repository adds CI, a README, and releases to maintain, and moving from 4 to 3 later is easy
- Do not decide by line or file count
- For 3 and 4, **always list it in the catalog** (`marketplace.json` and the README of `knk1313/skills`). An unlisted skill is missing from the bundled zips. For 2, add only a row to that README

## 3. Write the content

Delegate drafting, trial runs, and trigger tuning to `skill-creator`, and pass it the rules in this section. If it is unavailable, write SKILL.md yourself and run two or three realistic requests through it.

### Language: instructions in English, Japanese where it does work

Only the AI reads SKILL.md and `references/`, so write the instructions there in English: steps, rules, reasons, conditions. Keep these in Japanese inside the same files:

- **`description`, all of it**: it has to react to requests typed in Japanese
- **Japanese that goes into the output**: sample sentences, heading templates, fixed output text, good/bad examples of notation rules. Translating them breaks the output
- Names of Japanese headings, files, or settings being referred to

State the output language in SKILL.md, because English instructions can pull the output into English. Files people read stay in Japanese: README, the catalog summary, `plugin.json`'s `description`, release notes, PRs. Code comments follow the repository.

To convert an existing Japanese skill, compare before and after and confirm that every Japanese sample and template is unchanged. Convert when the skill is being revised anyway, not all in one sweep unless asked.

### Generality: do not copy the conversation into the skill

A skill is usually requested right after one specific task, whose subject, tools, and wording leak into it. The skill then fires only on similar topics, or bends other topics toward them.

1. Sort what the conversation contains. Keep what is true whenever the skill runs (purpose, steps, lasting preferences). Leave out what was true only this time (subject, names, numbers, dates, the tool that happened to be open). If guessing wrong would change the scope, ask one short question; otherwise take the general reading and tell the user
2. State each rule as a principle with its reason. Add examples only where the rule is easily misread, two or more from clearly different fields, none of them the originating task. If only one fits, use `<placeholder>`
3. In `description`, give kinds of request plus varied Japanese phrasings, not only the sentence typed this time
4. Do not over-generalize. If the skill is meant for one field or one tool, keep that scope and say so

Check: would someone who never saw this conversation understand every example? With all examples removed, do the rules still say what to do? Include a request from a different field in the trial runs.

### Length: keep only what every run needs

| Part | Loaded | Put here |
| --- | --- | --- |
| `description` | In every conversation, even when the skill is not used | What it does and when to use it |
| SKILL.md body | Every time the skill runs, and it stays in the context | Only what every run needs: steps, decisions, rules that change the result |
| `references/` | Only when a step says to read it | Particular cases, long tables, templates, background |
| `scripts/` | Only the output, when run | Work with a fixed procedure |

Go through the draft line by line and ask "would the result get worse without this line?". If not, delete it: what the AI already knows, a rule stated twice, reasons and examples that change no decision. Move steps that most runs do not meet to `references/`, and leave one line saying when to read which file.

Do not cut conditions, limits, safety rules, or output samples to save length. After shortening, run the same requests again and confirm that the output has not become worse. When revising, look for lines to remove as well as lines to add.

### Ready to distribute

- `name` equals the folder name: lowercase letters, digits, hyphens, up to 64 characters, without `claude` or `anthropic`
- `description` says when to use the skill, up to 1,024 characters. If a similar skill exists, say which one to use when
- If it relies on something only the user's environment has (memory files, a particular folder, another skill), write **what to do when that is missing**. For a required skill, include a line that tells the user how to install it
- It becomes public. Leave out real names, email addresses, client names, keys, and verbatim quotes from conversations. Refer to the owner as `knk1313`
- Say in SKILL.md at which step to read each file in `references/` and run each script

## 4. Place it

`scripts/skill_repo.py` creates the standard files and registers the skill (Python 3.9+, standard library only). Use it instead of editing by hand, which tends to miss a file. `--summary` is shown to people in the catalog, so write one Japanese sentence of the form 「〜するスキル」.

```bash
python3 scripts/skill_repo.py add-plugin --catalog <path-to-skills-repo> --skill <skill-folder> \
  --category research|productivity|development --summary "<Japanese sentence>"
```

This is for case 4. For cases 2 and 3, read `references/placement.md`.

## 5. Check it

```bash
python3 scripts/skill_repo.py check <repo-path> [<repo-path> ...]
```

It also finds content that changed without a version bump. That check reads git history, so in a shallow clone run `git fetch --unshallow` first.

Fix every `NG` before continuing. A `注意` (warning) may stay if it is intentional; tell the user why. Also run `claude plugin validate .` when available. The script cannot judge language, generality, or length, so review those against step 3 yourself.

## 6. Bump the version and ship

**`version` in `plugin.json` is the only source of the version.** Bump it in the same PR as the content change. For `plugins/` and separate repositories, packaging runs automatically after the merge; do not tag a skill's version by hand.

| Digit | Change |
| --- | --- |
| X | Users must change something to keep working: a renamed skill, a new requirement, an incompatible output format or argument |
| Y | It can do more, or triggers in more situations |
| Z | Fixes, wording, translation of the instructions, updated internal packages |

- Start at `0.1.0`. Until `1.0.0`, an incompatible change may use Y
- Do not bump for changes only to the README, tests, or CI

Commit, push, and open PRs only when the user asks. When asked, follow the repository's PR template (use the `create-pr` skill if present).

Read `references/release.md` for verifying delivery after the merge, migrating a repository, renaming or retiring a skill, and diagnosing an update that does not arrive.

## 7. Report

1. The place and the reason
2. The version (before → after) and what changes for users
3. What was generalized: the incidental details left out, and any scope choice the user may want to overturn
4. The check result, with the reason for each remaining `注意`
5. What the user must do by hand, such as merging the PR or uploading the zip to the app again

"Written", "PR opened", "merged", "Release created", and "installed in the app" are separate stages. Report only the stage you confirmed.
