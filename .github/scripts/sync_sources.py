#!/usr/bin/env python3
"""別のリポジトリのスキルの版が上がったら、カタログの参照先を新しいコミットに書き換え、PRを通して main に入れる。

Claudeアプリの自動同期は、このリポジトリの変更をきっかけに動く。別のリポジトリだけが変わっても、
カタログにコミットがなければ同期されないおそれがあるため、版が上がるたびにここへコミットを作る。

カタログの各項目の source.sha に、本体の main のコミットを書く。版（plugin.json の version）が同じあいだは書き換えない。
main は保護されているので、直接は書き込まない。PRを作り、CIの check が成功してからマージする。

使い方:
    python3 .github/scripts/sync_sources.py [--dry-run]

環境変数:
    SYNC_TOKEN         PRを作ってマージするトークン（このリポジトリだけの Contents と Pull requests の読み書き）。
                       GITHUB_TOKEN で作ったPRではCIが自動で走らず、check が通らないので別に要る
    GH_TOKEN           公開のリポジトリと、CIの結果を読むトークン
    GITHUB_REPOSITORY  このリポジトリ（owner/repo）

Python の標準ライブラリと gh だけを使う。
"""

from __future__ import annotations

import base64
import json
import os
import re
import subprocess
import sys
import time

CATALOG = ".claude-plugin/marketplace.json"
MANIFEST = ".claude-plugin/plugin.json"
BRANCH = "chore/sync-external-sources"
CHECK = "check"
SEMVER = re.compile(r"\d+\.\d+\.\d+")
WAIT_SECONDS, INTERVAL = 600, 10


class Stop(Exception):
    """続けられない理由。"""


def api(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
    """GitHubのREST APIを呼び、結果を返す。見つからない（404）ときは None。"""
    env = dict(os.environ)
    if token:
        env["GH_TOKEN"] = token
    args = ["gh", "api", path, "-X", method]
    if body is not None:
        args += ["--input", "-"]
    result = subprocess.run(args, input=json.dumps(body) if body is not None else None, capture_output=True, text=True, env=env)
    if result.returncode != 0:
        if "HTTP 404" in result.stderr:
            return None
        raise Stop(f"{method} {path} に失敗した: {result.stderr.strip()}")
    return json.loads(result.stdout) if result.stdout.strip() else {}


def read_file(repo: str, path: str, ref: str) -> tuple[str, str]:
    """ファイルの中身と、書き換えに要るblobのSHAを返す。"""
    data = api(f"repos/{repo}/contents/{path}?ref={ref}")
    if data is None:
        raise Stop(f"{repo} の {ref} に {path} がない")
    return base64.b64decode(data["content"]).decode("utf-8"), data["sha"]


def version_at(repo: str, ref: str) -> str:
    version = str(json.loads(read_file(repo, MANIFEST, ref)[0]).get("version"))
    if not SEMVER.fullmatch(version):
        raise Stop(f"{repo} の版「{version}」が x.y.z の形ではない")
    return version


def update_catalog(catalog: dict) -> tuple[list[str], list[str]]:
    """版が変わった項目の source.sha を書き換える。(変更の説明, 読めなかった項目) を返す。

    1つのリポジトリが読めなくても、ほかのスキルの更新は止めない。
    """
    changes, errors = [], []
    for plugin in catalog["plugins"]:
        source = plugin["source"]
        if not isinstance(source, dict) or source.get("source") != "github":
            continue
        try:
            repo, pinned = source["repo"], source.get("sha")
            head = (api(f"repos/{repo}/commits/HEAD") or {}).get("sha")
            if not head:
                raise Stop(f"{repo} を読めない")
            if head == pinned:
                continue
            after = version_at(repo, head)
            before = version_at(repo, pinned) if pinned else None
        except Stop as e:
            errors.append(str(e))
            continue
        if before == after:
            continue
        source["sha"] = head
        changes.append(f"{plugin['name']} {before} → {after}" if before else f"{plugin['name']} {after}")
    return changes, errors


def dump(catalog: dict) -> str:
    return json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"


def open_pr(repo: str, base_sha: str, blob: str, text: str, changes: list[str], token: str) -> tuple[int, str]:
    """PRを作り、(番号, 先頭のコミット) を返す。同じ中身のPRが開いたままなら、それを使う。"""
    owner = repo.split("/")[0]
    for pr in api(f"repos/{repo}/pulls?state=open&head={owner}:{BRANCH}") or []:
        if read_file(repo, CATALOG, pr["head"]["sha"])[0] == text:
            return pr["number"], pr["head"]["sha"]
    if api(f"repos/{repo}/git/ref/heads/{BRANCH}") is not None:
        api(f"repos/{repo}/git/refs/heads/{BRANCH}", "DELETE", token=token)
    api(f"repos/{repo}/git/refs", "POST", {"ref": f"refs/heads/{BRANCH}", "sha": base_sha}, token)
    title = "chore: 別リポジトリのスキルの版をカタログに反映する"
    commit = api(
        f"repos/{repo}/contents/{CATALOG}", "PUT",
        {
            "message": title + "\n\n" + "\n".join(f"- {c}" for c in changes),
            "content": base64.b64encode(text.encode()).decode(), "sha": blob, "branch": BRANCH,
        },
        token,
    )
    body = "\n".join([
        "## 👏 解決する issue / Resolved Issues", "", "- なし", "",
        "## 📝 関連する issue / Related Issues", "", "- なし", "",
        "## ⛏ 変更内容 / Details of Changes", "",
        *[f"- {c}" for c in changes],
        "- `sync-sources.yml`が自動で作ったPR。`check`が成功すると、自動でマージする", "",
        "## 📸 スクリーンショット / Screenshots", "", "なし",
    ])
    pr = api(f"repos/{repo}/pulls", "POST", {"title": title, "head": BRANCH, "base": "main", "body": body}, token)
    if not commit or not pr:
        raise Stop("PRを作れない。SYNC_TOKEN の権限を確かめる")
    return pr["number"], commit["commit"]["sha"]


def wait_check(repo: str, sha: str) -> None:
    """CIの check が成功するまで待つ。失敗か時間切れなら Stop。"""
    deadline = time.monotonic() + WAIT_SECONDS
    while time.monotonic() < deadline:
        runs = (api(f"repos/{repo}/commits/{sha}/check-runs?check_name={CHECK}") or {}).get("check_runs", [])
        if runs and all(r["status"] == "completed" for r in runs):
            if all(r["conclusion"] == "success" for r in runs):
                return
            raise Stop(f"{CHECK} が成功していないので、マージしない")
        time.sleep(INTERVAL)
    raise Stop(f"{CHECK} が{WAIT_SECONDS}秒以内に終わらない。PRは開いたまま残し、次の実行でもう一度確かめる")


def sync(repo: str, token: str | None, dry_run: bool) -> int:
    base_sha = (api(f"repos/{repo}/commits/main") or {}).get("sha")
    if not base_sha:
        raise Stop(f"{repo} の main を読めない")
    before, blob = read_file(repo, CATALOG, base_sha)
    catalog = json.loads(before)
    changes, errors = update_catalog(catalog)
    for error in errors:
        print(f"::error::{error}")
    if not changes:
        print("版が上がったスキルはない")
    else:
        print("\n".join(changes))
        if dry_run:
            print("--dry-run のため、PRは作らない")
        elif not token:
            print("::warning::シークレット CATALOG_SYNC_TOKEN がないので、カタログに反映できない")
        else:
            number, head = open_pr(repo, base_sha, blob, dump(catalog), changes, token)
            print(f"PR #{number} の {CHECK} を待つ")
            wait_check(repo, head)
            if api(f"repos/{repo}/pulls/{number}/merge", "PUT", {"merge_method": "squash", "sha": head}, token) is None:
                raise Stop(f"PR #{number} をマージできない。SYNC_TOKEN の権限を確かめる")
            print(f"PR #{number} をマージした")
            if api(f"repos/{repo}/git/ref/heads/{BRANCH}") is not None:
                api(f"repos/{repo}/git/refs/heads/{BRANCH}", "DELETE", token=token)
    return 1 if errors else 0


def main(argv: list[str]) -> int:
    try:
        return sync(os.environ["GITHUB_REPOSITORY"], os.environ.get("SYNC_TOKEN") or None, "--dry-run" in argv)
    except Stop as e:
        print(f"::error::{e}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
