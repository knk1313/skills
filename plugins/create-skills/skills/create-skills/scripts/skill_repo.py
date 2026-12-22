#!/usr/bin/env python3
"""スキルをリポジトリに置き、カタログに載せ、決まりどおりかを点検する。

    add-plugin  カタログのリポジトリの plugins/ にスキルを内包する
    new-repo    個別リポジトリの一式を作る
    register    個別リポジトリのスキルをカタログに載せる
    check       リポジトリを点検する（NGがあれば終了コード1）

Python 3.9以上の標準ライブラリと、check では git を使う。git の履歴は読むだけで変えない。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "standalone"
HEADINGS = {"research": "### 調査系", "productivity": "### 日常系", "development": "### 開発系"}
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
JUNK = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "node_modules", ".git")
LEAKS = [
    ("ホームの絶対パス", re.compile(r"/(?:Users|home)/[A-Za-z0-9_.-]+/")),
    ("メールアドレス", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}")),
    ("鍵やトークンらしい文字列", re.compile(r"BEGIN [A-Z ]*PRIVATE KEY|\bgh[pousr]_\w{20,}|\bsk-[\w-]{20,}|\bAKIA[A-Z0-9]{16}\b")),
    ("記憶のファイルのパス", re.compile(r"/(?:topics|areas|people)/[\w-]+\.md")),
]
SAMPLE_MAIL = re.compile(r"@(?:[\w-]+\.)*example\.(?:com|org|net|jp|co\.jp)$|^git@")


class Stop(Exception):
    pass


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Stop(f"{path} がない")
    except json.JSONDecodeError as e:
        raise Stop(f"{path} をJSONとして読めない: {e}")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def frontmatter(skill_dir: Path) -> dict[str, str]:
    path = skill_dir / "SKILL.md"
    if not path.is_file():
        raise Stop(f"{path} がない")
    match = re.match(r"---\r?\n(.*?)\r?\n---\s*(?:\n|$)", path.read_text(encoding="utf-8"), re.S)
    if not match:
        raise Stop(f"{path} の先頭に --- で囲んだ設定がない")
    fields = {}
    for key in ("name", "description"):
        found = re.search(rf"^{key}:[ \t]*(.*)((?:\n[ \t]+.*)*)", match[1], re.M)
        if not found:
            continue
        first = found[1].strip()
        rest = " ".join(line.strip() for line in found[2].splitlines()).strip()
        value = rest if re.fullmatch(r"[|>][+-]?", first) else f"{first} {rest}".strip()
        if len(value) > 1 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[key] = value
    return fields


def skill_errors(skill_dir: Path) -> list[str]:
    try:
        fields = frontmatter(skill_dir)
    except Stop as e:
        return [str(e)]
    errors = []
    name, description = fields.get("name", ""), fields.get("description", "")
    if name != skill_dir.name:
        errors.append(f"name「{name}」がフォルダー名「{skill_dir.name}」と違う")
    if not NAME.fullmatch(name) or len(name) > 64:
        errors.append(f"name「{name}」が小文字・数字・ハイフンの64文字以内ではない")
    if re.search(r"claude|anthropic", name):
        errors.append(f"name「{name}」に claude か anthropic が入っている")
    if not description:
        errors.append("description がない")
    elif len(description) > 1024:
        errors.append(f"description が{len(description)}文字ある（1,024文字まで）")
    return errors


def checked_name(skill_dir: Path) -> str:
    errors = skill_errors(skill_dir)
    if errors:
        raise Stop(f"{skill_dir}: " + "、".join(errors))
    return skill_dir.name


def manifest(name: str, summary: str, owner: str, repo: str, version: str) -> dict:
    return {
        "name": name,
        "description": summary,
        "author": {"name": owner},
        "repository": f"https://github.com/{owner}/{repo}",
        "version": version,
    }


def check_version(version: str) -> None:
    if not SEMVER.fullmatch(version):
        raise Stop(f"版「{version}」が x.y.z の形ではない")


# --- カタログ ---------------------------------------------------------------


def prepare_catalog(root: Path, name: str, source, summary: str, category: str, link: str) -> tuple[dict, str]:
    """カタログとREADMEの新しい中身を返す。書き込みは、すべて確かめてから呼び出し側で行う。"""
    catalog = read_json(root / ".claude-plugin" / "marketplace.json")
    if any(p["name"] == name for p in catalog["plugins"]):
        raise Stop(f"{name} はもうカタログに載っている")
    owner = catalog["owner"]["name"]
    home = link if link.startswith("https://") else f"https://github.com/{owner}/{root_repo(root)}/tree/main/{link}"
    catalog["plugins"].append(
        {"name": name, "source": source, "description": summary, "category": category, "homepage": home}
    )
    readme = (root / "README.md").read_text(encoding="utf-8")
    return catalog, add_to_readme(readme, name, link, summary, category, catalog["name"])


def root_repo(root: Path) -> str:
    url = git(root, "config", "--get", "remote.origin.url") or ""
    return re.sub(r"\.git$", "", url.rstrip("/")).rsplit("/", 1)[-1] or "skills"


def add_to_readme(text: str, name: str, link: str, summary: str, category: str, market: str) -> str:
    lines = text.split("\n")
    installs = [i for i, line in enumerate(lines) if re.match(rf"/plugin install \S+@{re.escape(market)}$", line)]
    if not installs:
        raise Stop("READMEに /plugin install の一覧が見つからない。手で足す")
    lines.insert(installs[-1] + 1, f"/plugin install {name}@{market}")

    cell = re.sub(r"(?<=[うくぐすつぶむる])スキル$", "", summary).replace("|", "\\|")
    row = f"| [{name}]({link}) | {cell} |"
    heading = HEADINGS[category]
    if heading in lines:
        i = lines.index(heading) + 1
        while i < len(lines) and not lines[i].startswith("|"):
            if lines[i].startswith("#"):
                raise Stop(f"READMEの「{heading}」に表がない。手で足す")
            i += 1
        while i < len(lines) and lines[i].startswith("|"):
            i += 1
        lines.insert(i, row)
    else:
        try:
            i = lines.index("## スキルを足すとき")
        except ValueError:
            raise Stop(f"READMEに「{heading}」がない。手で足す")
        lines[i:i] = [heading, "", "| スキル | 内容 |", "| --- | --- |", row, ""]
    return "\n".join(lines)


def save_catalog(root: Path, catalog: dict, readme: str) -> None:
    write_json(root / ".claude-plugin" / "marketplace.json", catalog)
    (root / "README.md").write_text(readme, encoding="utf-8")


def add_plugin(args) -> None:
    root, skill = Path(args.catalog).resolve(), Path(args.skill).resolve()
    name = checked_name(skill)
    check_version(args.version)
    dest = root / "plugins" / name
    if dest.exists():
        raise Stop(f"{dest} がもうある")
    link = f"plugins/{name}"
    catalog, readme = prepare_catalog(root, name, f"./{link}", args.summary, args.category, link)
    shutil.copytree(skill, dest / "skills" / name, ignore=JUNK)
    write_json(
        dest / ".claude-plugin" / "plugin.json",
        manifest(name, args.summary, catalog["owner"]["name"], root_repo(root), args.version),
    )
    save_catalog(root, catalog, readme)
    print(f"{dest} に置き、カタログとREADMEに載せた（v{args.version}）")


def register(args) -> None:
    root = Path(args.catalog).resolve()
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repo):
        raise Stop("--repo は 持ち主/リポジトリ の形で渡す")
    name = args.name or args.repo.split("/")[1]
    source = {"source": "github", "repo": args.repo}
    save_catalog(root, *prepare_catalog(root, name, source, args.summary, args.category, f"https://github.com/{args.repo}"))
    print(f"{name} を {args.repo} へのリンクとしてカタログとREADMEに載せた")


def new_repo(args) -> None:
    dest, skill = Path(args.dest).resolve(), Path(args.skill).resolve()
    name = checked_name(skill)
    check_version(args.version)
    if dest.exists() and any(p.name != ".git" for p in dest.iterdir()):
        raise Stop(f"{dest} が空ではない")
    if dest == skill or skill in dest.parents:
        raise Stop("--dest をスキルのフォルダーの中にしない")
    shutil.copytree(skill, dest / "skills" / name, ignore=JUNK)
    write_json(dest / ".claude-plugin" / "plugin.json", manifest(name, args.summary, args.owner, name, args.version))
    write_json(
        dest / ".claude-plugin" / "marketplace.json",
        {
            "name": name,
            "owner": {"name": args.owner},
            "description": f"{name} スキルを Claude Code プラグインとして配布するマーケットプレイス",
            "plugins": [{"name": name, "source": "./", "description": args.summary}],
        },
    )
    shutil.copytree(ASSETS / "github", dest / ".github", dirs_exist_ok=True)
    shutil.copy(ASSETS / "gitignore", dest / ".gitignore")
    readme = (ASSETS / "README.md").read_text(encoding="utf-8")
    for key, value in (("name", name), ("summary", args.summary), ("owner", args.owner)):
        readme = readme.replace("{{" + key + "}}", value)
    (dest / "README.md").write_text(readme, encoding="utf-8")
    print(f"{dest} に個別リポジトリの一式を作った（v{args.version}）。READMEの「使い方」を書く")


# --- 点検 -------------------------------------------------------------------


def git(root: Path, *args: str) -> str | None:
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def version_at(root: Path, ref: str, path: str) -> str | None:
    text = git(root, "show", f"{ref}:{path}")
    try:
        return json.loads(text).get("version") if text else None
    except json.JSONDecodeError:
        return None


def unbumped(root: Path, plugin: Path, version: str) -> tuple[str, str] | None:
    """使う人に届く中身を変えたのに、版が同じままなら (種類, 説明) を返す。"""
    if git(root, "rev-parse", "HEAD") is None:
        return None
    if git(root, "rev-parse", "--is-shallow-repository") == "true":
        return "注意", "履歴が浅く、版の上げ忘れを確かめられない"
    rel = plugin.relative_to(root)
    path = str(rel / ".claude-plugin" / "plugin.json")
    body = [str(rel / d) for d in ("skills", "commands", "agents", "hooks")]
    main = next((r for r in ("origin/main", "main") if git(root, "rev-parse", "--verify", "-q", r)), "HEAD")
    base = git(root, "merge-base", main, "HEAD") or "HEAD"
    if version_at(root, base, path) != version:
        return None  # 新しいスキルか、今の変更で版を上げている
    # mainに今の版が入った時点を、mainの本流だけをたどって探す
    since = base
    for commit in (git(root, "log", "--first-parent", "-m", "--format=%H", base, "--", path) or "").split():
        if version_at(root, commit, path) != version:
            break
        since = commit
    changed = git(root, "diff", "--name-only", since, "--", *body) or ""
    new = git(root, "ls-files", "--others", "--exclude-standard", "--", *body) or ""
    files = sorted(set(changed.split("\n") + new.split("\n")) - {""})
    if files:
        return "NG", f"v{version} にしたあとに中身が変わったのに、版が同じ（{len(files)}ファイル。例：{files[0]}）"
    return None


def check_skill(skill: Path, plugin: Path) -> list[tuple[str, str]]:
    found = [("NG", e) for e in skill_errors(skill)]
    if not (skill / "SKILL.md").is_file():
        return found
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    if text.count("\n") > 500:
        found.append(("注意", "SKILL.md が500行を超えている。references/ に分ける"))
    for ref in sorted(set(re.findall(r"(?<![\w/.-])(?:references|scripts|assets)/[\w./-]*\w", text))):
        if not (skill / ref).exists() and not (plugin / ref).exists():
            found.append(("注意", f"SKILL.md に出てくる {ref} がない"))
    for file in sorted(p for p in skill.rglob("*") if p.is_file()):
        if "node_modules" in file.parts or file.name.endswith("lock.json") or file.stat().st_size > 300_000:
            continue
        try:
            body = file.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pattern in LEAKS:
            hit = next((m[0] for m in pattern.finditer(body) if not SAMPLE_MAIL.search(m[0])), None)
            if hit:
                shown = "" if label.startswith("鍵") else f"「{hit}」"
                found.append(("注意", f"{file.relative_to(skill)} に{label}{shown}がある。公開してよいか確かめる"))
    return found


def check_plugin(root: Path, plugin: Path, name: str) -> list[tuple[str, str]]:
    try:
        data = read_json(plugin / ".claude-plugin" / "plugin.json")
    except Stop as e:
        return [("NG", str(e))]
    found = []
    if data.get("name") != name:
        found.append(("NG", f"plugin.json の name「{data.get('name')}」がカタログの「{name}」と違う"))
    version = data.get("version")
    if version is None:
        found.append(("NG", "plugin.json に version がない。Claude Codeとアプリで届く中身がずれる"))
    elif not SEMVER.fullmatch(str(version)):
        found.append(("NG", f"version「{version}」が x.y.z の形ではない"))
    else:
        found += filter(None, [unbumped(root, plugin, version)])
    skills = sorted(p for p in (plugin / "skills").glob("*") if p.is_dir())
    if not skills:
        found.append(("NG", "skills/ にスキルがない"))
    for skill in skills:
        prefix = "" if skill.name == name else f"{skill.name}: "
        found += [(level, prefix + message) for level, message in check_skill(skill, plugin)]
    return found


def check_repo(root: Path) -> list[tuple[str, str, str]]:
    """(対象, 種類, 説明) の一覧を返す。"""
    catalog = read_json(root / ".claude-plugin" / "marketplace.json")
    entries = catalog["plugins"]
    out: list[tuple[str, str, str]] = []
    hosted = (root / "plugins").is_dir()
    readme = (root / "README.md").read_text(encoding="utf-8") if (root / "README.md").is_file() else ""
    for entry in entries:
        name, source = entry["name"], entry["source"]
        found = []
        if "version" in entry:
            found.append(("NG", "カタログの項目に version がある。plugin.json だけに書く"))
        if hosted:
            if f"[{name}](" not in readme:
                found.append(("NG", "READMEの表にない"))
            if f"/plugin install {name}@{catalog['name']}\n" not in readme:
                found.append(("NG", "READMEの /plugin install の一覧にない"))
        if isinstance(source, str):
            found += check_plugin(root, (root / source).resolve(), name)
        out += [(name, *f) for f in found]
    if hosted:
        listed = {e["name"] for e in entries}
        for path in sorted((root / "plugins").iterdir()):
            if path.is_dir() and path.name not in listed:
                out.append((path.name, "NG", "plugins/ にあるのにカタログに載っていない"))
    elif not (root / "commands").is_dir():  # コマンドを持つものはClaude Codeだけで使い、zipを配らない
        flows = [p.read_text(encoding="utf-8") for p in (root / ".github" / "workflows").glob("*.y*ml")]
        if not any("gh release create" in f and "plugin.json" in f for f in flows):
            out.append((root.name, "注意", "版を上げてマージしたときにReleaseを作る仕組みがない"))
    junk = [f for f in (git(root, "ls-files") or "").split("\n") if re.search(r"__pycache__/|\.pyc$|\.DS_Store$", f)]
    if junk:
        out.append((root.name, "注意", f"要らないファイルがgitに入っている（{junk[0]}）"))
    return out


def check(args) -> int:
    failed = False
    for path in args.repos:
        root = Path(path).resolve()
        print(f"## {root.name}")
        try:
            results = check_repo(root)
        except Stop as e:
            results = [(root.name, "NG", str(e))]
        for target, level, message in results:
            print(f"{level}\t{target}\t{message}")
        if not results:
            print("問題なし")
        failed |= any(level == "NG" for _, level, _ in results)
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("add-plugin", help="plugins/ に内包する")
    p.add_argument("--catalog", required=True, help="カタログのリポジトリの場所")
    p.add_argument("--skill", required=True, help="SKILL.md のあるフォルダー")
    p.add_argument("--category", required=True, choices=HEADINGS)
    p.add_argument("--summary", required=True, help="「〜するスキル」の一文")
    p.add_argument("--version", default="0.1.0")
    p.set_defaults(run=add_plugin)

    p = sub.add_parser("new-repo", help="個別リポジトリの一式を作る")
    p.add_argument("--dest", required=True)
    p.add_argument("--skill", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--owner", default="knk1313")
    p.add_argument("--version", default="0.1.0")
    p.set_defaults(run=new_repo)

    p = sub.add_parser("register", help="個別リポジトリをカタログに載せる")
    p.add_argument("--catalog", required=True)
    p.add_argument("--repo", required=True, help="持ち主/リポジトリ")
    p.add_argument("--name", help="プラグイン名（リポジトリ名と違うとき）")
    p.add_argument("--category", required=True, choices=HEADINGS)
    p.add_argument("--summary", required=True)
    p.set_defaults(run=register)

    p = sub.add_parser("check", help="点検する")
    p.add_argument("repos", nargs="+")
    p.set_defaults(run=check)

    args = parser.parse_args(argv)
    try:
        return args.run(args) or 0
    except Stop as e:
        print(f"止めた: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
