# How versions and distribution work

## Contents

- Why `version` is always set
- From merge to delivery
- Verifying delivery
- Migrating a repository that has no `version`
- Moving a skill from `plugins/` to its own repository
- Renaming and retiring
- When an update does not arrive

## Why `version` is always set

Claude Code compares the installed version string with the newly computed one and replaces the copy only when they differ.

| `version` in `plugin.json` | Claude Code | Zip from the Release |
| --- | --- | --- |
| Not set | Changes with every commit to `main` | Stays at the last Release |
| Set, but not bumped | Does not change | Stays at the last Release |
| Set, and bumped in the same PR | Moves to that version | A Release with the same version is created |

Without it, the same skill differs between places on the same day, and a bug report cannot be tied to a version. Use the third row everywhere. Its weakness is a forgotten bump, which `skill_repo.py check` and the CI of `skills` and of separate repositories catch.

Do not set `version` in the catalog entry. When both exist, `plugin.json` wins and the number in the catalog becomes wrong.

Source: Claude Code docs, [Versions and updates](https://code.claude.com/docs/en/plugins/loading.md#versions-and-updates) and [Release a new version](https://code.claude.com/docs/en/plugins/host-marketplace.md#release-a-new-version).

## From merge to delivery

| Place | Done by a person | Done automatically |
| --- | --- | --- |
| `plugins/` in `skills` | Merge the PR with the bump | `bundle.yml` replaces the zip in the `all-skills` Release |
| Separate repository | Merge the PR with the bump | `release.yml` creates the `vX.Y.Z` tag and Release with the zip. On their hourly runs, `sync-sources.yml` in `skills` moves `source.sha` in the catalog to the new commit, and `bundle.yml` picks the zip up into `all-skills` |
| `harness` | Merge the PR with the bump | `sync-sources.yml` moves `source.sha`. There is no Release or zip |

Never write `source.sha` by hand. The apps sync when the `skills` repository changes, so this commit is what carries an update from another repository to them.

Tags on the `skills` repository itself mark milestones of the catalog and are not needed to deliver a skill. Follow 「版の管理」 in its README when adding one.

On the receiving side:

- Apps: automatic when the marketplace `knk1313/skills` is added and "Sync automatically" is on. A newly listed skill still has to be added once by hand
- Claude Code signed in to the same account: plugins added in the app arrive at the next start as `@synced`. Do not also install them from the command line, because the local copy wins and hides the synced one
- Claude Code without that account: `/plugin marketplace update knk1313-skills`, unless auto-update is on for this marketplace in `/plugin`
- A skill uploaded to the app as a zip never updates by itself

## Verifying delivery

```bash
gh release view v<version> --repo knk1313/<skill-name>   # separate repository
gh release view all-skills --repo knk1313/skills         # is the version in the table updated?
claude plugin update <skill-name>@knk1313-skills         # Claude Code
```

## Migrating a repository that has no `version`

1. See whether `skills/` changed after the last tag: `git log <last-tag>..origin/main --oneline -- skills`
2. Add `version` to `plugin.json`: the next version if it changed, the same as the last tag if not
3. Add `assets/standalone/github/workflows/release.yml` as `.github/workflows/release.yml` and delete the old `release-zip.yml`, since two release mechanisms would both run. A repository that already has an equivalent `release-on-main.yml` can stay as it is
4. Add the version check from `assets/standalone/github/workflows/ci.yml` to its CI
5. If Dependabot updates packages inside `skills/`, that check stops its PRs. Add a patch bump to the PR before merging
6. Fix the README and AGENTS.md where they say that versions live only in git tags or that tags are pushed by hand

## Moving a skill from `plugins/` to its own repository

1. Create it with `new-repo`, using a version higher than the one in `plugins/`. An equal or lower one makes the order of versions ambiguous
2. Confirm that its first Release exists
3. Point `source` and `homepage` in the catalog and the README link to the new repository, and delete `plugins/<skill-name>/`. Keep `name`, because changing it breaks existing installs

## Renaming and retiring

To change only the label, set `displayName` in `plugin.json`. To change the name itself or remove a skill, add `renames` at the top level of the catalog. Existing installs then move to the new name or are dropped.

```json
"renames": { "<old-name>": "<new-name>", "<removed-name>": null }
```

Never delete old lines from `renames`: someone updating from an old version follows them in order. The old skill stays in the apps, so tell the user to delete it there by hand.

## When an update does not arrive

| Symptom | Look at |
| --- | --- |
| Claude Code says "latest" but the content is old | Whether `version` in `plugin.json` was bumped |
| No Release was created | The `release.yml` run in Actions: is `version` in `x.y.z` form, and does that Release already exist? |
| Missing from `all-skills` | Whether it is in the catalog, and whether the latest Release of its repository has a zip |
| A skill from another repository is old everywhere | The `sync-sources.yml` run in Actions of `skills`: an expired `CATALOG_SYNC_TOKEN`, or a PR left open because `check` failed |
| Only the app is old | Whether "Sync automatically" is on, and whether an old copy uploaded as a zip remains |
| Claude Code is older than the app | Whether a local install (`@knk1313-skills`) hides the `@synced` one |
| The same skill appears twice | Whether it is installed from both `<skill-name>@<skill-name>` and `<skill-name>@knk1313-skills` |
