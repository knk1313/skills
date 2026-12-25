#!/usr/bin/env python3
"""全スキルの最新のzipを集め、このリポジトリの Release「all-skills」にまとめて添付する。

カタログ（.claude-plugin/marketplace.json）に載ったスキルごとに、次のzipを集める。
    - 別のリポジトリのスキル：そのリポジトリの最新の Release に添付されたzip
    - plugins/ のスキル：このリポジトリの main から作ったzip（release-zip.yml と同じ作り方）

各スキルの版と、別のリポジトリの Release に付いたzipが前回と同じなら、何もしない（--force で作り直す）。
前回の版とzipのIDは、Release の本文の末尾に書いた <!-- state: ... --> の行で覚える。版だけを覚えると、
Release ができてからzipが付くまでの間に動いたとき、zipのないまま「前回と同じ」とみなし続ける。

使い方:
    python3 .github/scripts/build_bundle.py [--force] [--dry-run]

環境変数:
    READ_TOKEN  別のリポジトリの Release を読むトークン。非公開のリポジトリを載せたときだけ要る。なければ GH_TOKEN を使う
    GH_TOKEN    このリポジトリの Release を作り、zipを添付するトークン

Python の標準ライブラリと gh だけを使う。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAG = "all-skills"
TITLE = "全スキルの最新のzip"
STATE_PREFIX = "<!-- state: "


def gh(*args: str, token: str | None = None, check: bool = True) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if token:
        env["GH_TOKEN"] = token
    return subprocess.run(["gh", *args], capture_output=True, text=True, env=env, check=check)


def repo_name() -> str:
    return os.environ.get("GITHUB_REPOSITORY") or json.loads(
        gh("repo", "view", "--json", "nameWithOwner").stdout
    )["nameWithOwner"]


def latest_release(repo: str, token: str | None) -> dict | None:
    """リポジトリの最新の Release のタグとzipの一覧を返す。Release がないか、読む権限がなければ（どちらも404）None。

    ほかの失敗（通信の切断、GitHubの障害、回数の上限）は止める。None で続けると、配っているzipを消してしまう。
    """
    result = gh("api", f"repos/{repo}/releases/latest", token=token, check=False)
    if result.returncode != 0:
        if "HTTP 404" in result.stderr:
            return None
        sys.exit(f"{repo} の最新の Release を取れないので、何も変えずに止める: {result.stderr.strip()}")
    data = json.loads(result.stdout)
    return {
        "tag": data["tag_name"],
        "url": data["html_url"],
        "zips": [a["name"] for a in data.get("assets", []) if a["name"].endswith(".zip")],
        "ids": [a["id"] for a in data.get("assets", []) if a["name"].endswith(".zip")],
    }


def download(repo: str, asset_id: int, path: Path, token: str | None) -> None:
    """Release のzipを1つ取る。gh api で取り、非公開のリポジトリでも同じトークンで読めるようにする。"""
    env = dict(os.environ)
    if token:
        env["GH_TOKEN"] = token
    with open(path, "wb") as f:
        subprocess.run(
            ["gh", "api", f"repos/{repo}/releases/assets/{asset_id}", "-H", "Accept: application/octet-stream"],
            stdout=f, env=env, check=True,
        )
    if not zipfile.is_zipfile(path):
        sys.exit(f"{repo} の {path.name} がzipとして読めない")


def build_local_zip(name: str, out: Path) -> tuple[str, Path]:
    """plugins/<name>/skills/<name> を、release-zip.yml と同じ形のzipにする。"""
    version = json.loads((ROOT / "plugins" / name / ".claude-plugin" / "plugin.json").read_text())["version"]
    path = out / f"{name}-v{version}.zip"
    base = ROOT / "plugins" / name / "skills"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for file in sorted((base / name).rglob("*")):
            if file.is_file() and file.name != ".DS_Store" and "__pycache__" not in file.parts:
                z.write(file, file.relative_to(base))
    return f"v{version}", path


def collect(out: Path, read_token: str | None) -> tuple[list[dict], list[Path]]:
    catalog = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    rows: list[dict] = []
    files: list[Path] = []
    for plugin in catalog["plugins"]:
        name, source = plugin["name"], plugin["source"]
        if isinstance(source, str) and source.startswith("./plugins/"):
            version, path = build_local_zip(name, out)
            rows.append({"name": name, "version": version, "where": "plugins/", "zips": [path.name]})
            files.append(path)
            continue
        repo = source["repo"]
        release = latest_release(repo, read_token)
        if release is None:
            rows.append({"name": name, "version": None, "where": repo, "zips": []})
            print(f"注意: {repo} の最新の Release を読めない（Release がないか、トークンに読む権限がない）", file=sys.stderr)
            continue
        target = out / name
        target.mkdir()
        for asset_id, zip_name in zip(release["ids"], release["zips"]):
            download(repo, asset_id, target / zip_name, read_token)
        rows.append({
            "name": name, "version": release["tag"], "where": repo,
            "zips": release["zips"], "ids": release["ids"], "url": release["url"],
        })
        if not release["zips"]:
            print(f"注意: {repo} の {release['tag']} にzipがない。添付されたら、次の実行で集める", file=sys.stderr)
        files.extend(sorted(target.glob("*.zip")))
    names = [f.name for f in files]
    duplicated = {n for n in names if names.count(n) > 1}
    if duplicated:
        sys.exit(f"zipの名前が重なっている: {', '.join(sorted(duplicated))}")
    return rows, files


def notes(rows: list[dict]) -> str:
    lines = [
        "カタログに載った全スキルの、最新の版のzipです。Claudeアプリ（claude.ai、デスクトップ）では、使いたいスキルのzipを設定のスキルの画面からアップロードします。",
        "",
        "このReleaseは、`.github/workflows/bundle.yml`が1時間ごとに作り直します。どれかのスキルの版が変わると、zipが入れ替わります。",
        "",
        "| スキル | 版 | 本体 | zip |",
        "| --- | --- | --- | --- |",
    ]
    for row in rows:
        version = row["version"] or "読めなかった"
        where = f"[{row['where']}]({row['url']})" if row.get("url") else row["where"]
        lines.append(f"| {row['name']} | {version} | {where} | {'、'.join(row['zips']) or 'なし'} |")
    state = ",".join("#".join([f"{r['name']}@{r['version'] or '-'}", *map(str, r.get("ids", []))]) for r in rows)
    lines += ["", f"{STATE_PREFIX}{state} -->"]
    return "\n".join(lines)


def previous(repo: str) -> dict | None:
    result = gh("release", "view", TAG, "--repo", repo, "--json", "body,assets", check=False)
    return json.loads(result.stdout) if result.returncode == 0 else None


def main(argv: list[str]) -> int:
    force, dry_run = "--force" in argv, "--dry-run" in argv
    read_token = os.environ.get("READ_TOKEN") or None
    repo = repo_name()
    with tempfile.TemporaryDirectory() as tmp:
        rows, files = collect(Path(tmp), read_token)
        body = notes(rows)
        state_line = body.splitlines()[-1]
        before = previous(repo)
        if before and state_line in before["body"] and not force:
            print("どのスキルの版もzipも前回と同じなので、作り直さない")
            return 0
        print(body)
        if dry_run:
            print("\n--dry-run のため、Release は変えない。集めたzip: " + ", ".join(f.name for f in files))
            return 0
        notes_file = Path(tmp) / "notes.md"
        notes_file.write_text(body)
        if before is None:
            gh("release", "create", TAG, "--repo", repo, "--title", TITLE, "--notes", "zipを添付しています。", "--latest=false")
        if files:
            gh("release", "upload", TAG, *map(str, files), "--repo", repo, "--clobber")
        # 古い版のzipを外す
        keep = {f.name for f in files}
        for asset in (before or {}).get("assets", []):
            if asset["name"] not in keep:
                gh("release", "delete-asset", TAG, asset["name"], "--repo", repo, "--yes")
        # 版の記録は最後に書く。先に書くと、添付に失敗しても次の実行が「前回と同じ」とみなし、古いzipが残り続ける
        gh("release", "edit", TAG, "--repo", repo, "--title", TITLE, "--notes-file", str(notes_file), "--latest=false")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
