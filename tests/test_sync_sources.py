"""sync_sources.py のテスト。GitHubには接続せず、偽のAPIで確かめる。"""

import base64
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
import sync_sources as s  # noqa: E402

HUB, EXT = "o/hub", "o/ext"


class FakeGitHub:
    def __init__(self, sha=None, versions=None, conclusion="success"):
        source = {"source": "github", "repo": EXT, **({"sha": sha} if sha else {})}
        self.catalog = {"plugins": [{"name": "ext", "source": source}, {"name": "local", "source": "./plugins/local"}]}
        self.versions = versions or {"new": "0.2.0", "old": "0.1.0"}
        self.conclusion = conclusion
        self.branch = None  # PRのブランチにあるカタログ
        self.prs = []
        self.merged = False
        self.writes = []

    def file(self, text):
        return {"content": base64.b64encode(text.encode()).decode(), "sha": "blob"}

    def __call__(self, path, method="GET", body=None, token=None):
        if method != "GET":
            assert token == "t", "書き込みには SYNC_TOKEN を使う"
            self.writes.append((method, path))
        if path == f"repos/{EXT}/commits/HEAD":
            return {"sha": "new"} if self.versions else None
        if path.startswith(f"repos/{EXT}/contents/"):
            return self.file(json.dumps({"version": self.versions[path.split("ref=")[1]]}))
        path = path.removeprefix(f"repos/{HUB}/")
        if path == "commits/main":
            return {"sha": "base"}
        if path.startswith("contents/") and method == "GET":
            return self.file(s.dump(self.catalog) if path.endswith("ref=base") else self.branch)
        if path.startswith("contents/"):
            self.branch = base64.b64decode(body["content"]).decode()
            return {"commit": {"sha": "head"}}
        if path.startswith("pulls?"):
            return self.prs
        if path == "pulls":
            self.prs = [{"number": 1, "head": {"sha": "head"}}]
            return self.prs[0]
        if path == "pulls/1/merge":
            assert body["sha"] == "head"
            self.merged = True
            return {}
        if path.startswith("git/ref/"):
            return {} if self.branch else None
        if path.startswith("git/refs"):
            if method == "DELETE":
                self.branch, self.prs = None, []
            return {}
        if path.startswith("commits/head/check-runs"):
            return {"check_runs": [{"status": "completed", "conclusion": self.conclusion}]}
        raise AssertionError(path)


def run(fake, *argv, token="t"):
    env = {"GITHUB_REPOSITORY": HUB, "SYNC_TOKEN": token}
    out = io.StringIO()
    with mock.patch.object(s, "api", fake), mock.patch.dict("os.environ", env), contextlib.redirect_stdout(out):
        return s.main(list(argv)), out.getvalue()


class SyncTest(unittest.TestCase):
    def test_版が上がるとshaを書き換えてマージする(self):
        fake = FakeGitHub(sha="old")
        merged = []
        original = fake.__call__

        def record(path, method="GET", body=None, token=None):
            if path.endswith("/merge"):
                merged.append(json.loads(fake.branch))
            return original(path, method, body, token)

        code, out = run(record)
        self.assertEqual(code, 0)
        self.assertTrue(fake.merged)
        self.assertEqual(merged[0]["plugins"][0]["source"]["sha"], "new")
        self.assertEqual(merged[0]["plugins"][1]["source"], "./plugins/local")
        self.assertIn("ext 0.1.0 → 0.2.0", out)

    def test_shaがない項目には今のコミットを書く(self):
        fake = FakeGitHub()
        self.assertEqual(run(fake)[0], 0)
        self.assertTrue(fake.merged)

    def test_コミットが進んでも版が同じなら何もしない(self):
        fake = FakeGitHub(sha="old", versions={"new": "0.1.0", "old": "0.1.0"})
        self.assertEqual(run(fake)[0], 0)
        self.assertEqual(fake.writes, [])

    def test_checkが失敗したらマージせず失敗で終わる(self):
        fake = FakeGitHub(sha="old", conclusion="failure")
        self.assertEqual(run(fake)[0], 1)
        self.assertFalse(fake.merged)

    def test_同じ中身のPRが残っていれば作り直さない(self):
        fake = FakeGitHub(sha="old", conclusion="failure")
        run(fake)
        fake.writes.clear()
        fake.conclusion = "success"
        self.assertEqual(run(fake)[0], 0)
        self.assertTrue(fake.merged)
        self.assertNotIn(("POST", f"repos/{HUB}/pulls"), fake.writes)

    def test_トークンがなければ警告だけ出して書き込まない(self):
        fake = FakeGitHub(sha="old")
        code, out = run(fake, token="")
        self.assertEqual((code, fake.writes), (0, []))
        self.assertIn("::warning::", out)

    def test_読めないリポジトリと崩れた版は失敗として知らせる(self):
        for versions in ({}, {"new": "main", "old": "0.1.0"}):
            fake = FakeGitHub(sha="old")
            fake.versions = versions
            code, out = run(fake)
            self.assertEqual((code, fake.writes), (1, []))
            self.assertIn("::error::", out)


if __name__ == "__main__":
    unittest.main()
