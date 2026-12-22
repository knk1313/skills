# Placing a skill outside `plugins/`

## Separate repository (case 3)

```bash
python3 scripts/skill_repo.py new-repo --dest <new-folder> --skill <skill-folder> --summary "<Japanese sentence>"
python3 scripts/skill_repo.py register --catalog <path-to-skills-repo> --repo knk1313/<skill-name> \
  --category research|productivity|development --summary "<Japanese sentence>"
```

- For a separate repository, add AGENTS.md, CLAUDE.md, and the issue and PR templates with `/harness:setup`, and fill in 「使い方」 in the README
- Register a separate repository only after its first Release exists. Registered earlier, it is missing from the bundled zips

## harness (case 2)

- Put the folder in `skills/<skill-name>/` of `knk1313/harness`
- Put a subagent that the skill calls in `agents/`, so that nothing has to be prepared by hand
- Bump the version in harness's `plugin.json`, and update its README
- Add a row for the skill to the 「開発系」 table in the README of `knk1313/skills`. The single `harness` entry in `marketplace.json` is enough
