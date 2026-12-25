"""build_bundle.py のテスト。GitHubには接続せず、偽の gh で確かめる。"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
import build_bundle as b  # noqa: E402

HUB, EXT = "o/hub", "o/ext"


class FakeGitHub:
    """Release「all-skills」と、別のリポジトリの最新の Release を1つずつ持つ。"""

    def __init__(self):
        self.version = "v0.1.0"
        self.zip_id = 1  # 別のリポジトリの Release に付いたzipのID。None ならまだ付いていない
        self.api_error = None  # 最新の Release を読むときの失敗
        self.fail = None  # 失敗させる release の操作
        self.body = None
        self.assets = set()
        self.uploads = 0

    def __call__(self, *args, token=None, check=True):
        code, out, err = self.answer(args)
        if code and check:
            raise subprocess.CalledProcessError(code, args, out, err)
        return subprocess.CompletedProcess(args, code, out, err)

    def answer(self, args):
        if args[0] == "api":
            if self.api_error:
                return 1, "", f"gh: {self.api_error}"
            zips = [{"id": self.zip_id, "name": f"ext-{self.version}.zip"}] if self.zip_id else []
            return 0, json.dumps({"tag_name": self.version, "html_url": "https://example.com", "assets": zips}), ""
        action = args[1]
        if action == self.fail:
            return 1, "", "gh: Server Error (HTTP 502)"
        if action == "view":
            if self.body is None:
                return 1, "", "release not found"
            return 0, json.dumps({"body": self.body, "assets": [{"name": n} for n in sorted(self.assets)]}), ""
        if action in ("create", "edit"):
            if "--notes-file" in args:
                self.body = Path(args[args.index("--notes-file") + 1]).read_text()
            else:
                self.body = args[args.index("--notes") + 1]
        elif action == "upload":
            self.uploads += 1
            self.assets |= {Path(a).name for a in args[3 : args.index("--repo")]}
        elif action == "delete-asset":
            self.assets.remove(args[3])
        return 0, "", ""


class BundleTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        source = {"source": "github", "repo": EXT}
        catalog = {"plugins": [{"name": "ext", "source": source}, {"name": "local", "source": "./plugins/local"}]}
        (self.root / ".claude-plugin").mkdir()
        (self.root / ".claude-plugin" / "marketplace.json").write_text(json.dumps(catalog))
        plugin = self.root / "plugins" / "local"
        (plugin / ".claude-plugin").mkdir(parents=True)
        (plugin / ".claude-plugin" / "plugin.json").write_text('{"version": "1.0.0"}')
        (plugin / "skills" / "local").mkdir(parents=True)
        (plugin / "skills" / "local" / "SKILL.md").write_text("x")
        self.fake = FakeGitHub()

    def run_main(self, *argv):
        def download(repo, asset_id, path, token):
            path.write_text("zip")

        quiet = contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())
        with mock.patch.object(b, "ROOT", self.root), mock.patch.object(b, "gh", self.fake), \
                mock.patch.object(b, "download", download), \
                mock.patch.dict("os.environ", {"GITHUB_REPOSITORY": HUB}), quiet[0], quiet[1]:
            return b.main(list(argv))

    def test_版が上がるとzipと一覧を入れ替える(self):
        self.assertEqual(self.run_main(), 0)
        self.assertEqual(self.fake.assets, {"ext-v0.1.0.zip", "local-v1.0.0.zip"})
        self.fake.version = "v0.2.0"
        self.assertEqual(self.run_main(), 0)
        self.assertEqual(self.fake.assets, {"ext-v0.2.0.zip", "local-v1.0.0.zip"})
        self.assertIn("ext@v0.2.0#1,local@v1.0.0 -->", self.fake.body)

    def test_Releaseにzipが後から付いたら次の実行で集める(self):
        self.run_main()
        # Release を作ってからzipを添付するまでの間に、まとめの処理が動いた
        self.fake.version, self.fake.zip_id = "v0.2.0", None
        self.run_main()
        self.fake.zip_id = 2
        self.run_main()
        self.assertEqual(self.fake.assets, {"ext-v0.2.0.zip", "local-v1.0.0.zip"})
        self.assertIn("| ext-v0.2.0.zip |", self.fake.body)

    def test_同じ版のzipを添付し直したら入れ替える(self):
        self.run_main()
        self.fake.uploads, self.fake.zip_id = 0, 2
        self.run_main()
        self.assertEqual(self.fake.uploads, 1)

    def test_版もzipも前回と同じなら何もしない(self):
        self.run_main()
        self.fake.uploads = 0
        self.run_main()
        self.assertEqual(self.fake.uploads, 0)

    def test_途中で失敗しても次の実行でやり直す(self):
        for action in ("upload", "delete-asset", "edit"):
            with self.subTest(action):
                self.fake = FakeGitHub()
                self.run_main()
                self.fake.version, self.fake.fail = "v0.2.0", action
                with self.assertRaises(subprocess.CalledProcessError):
                    self.run_main()
                self.fake.fail = None
                self.run_main()
                self.assertEqual(self.fake.assets, {"ext-v0.2.0.zip", "local-v1.0.0.zip"})
                self.assertIn("ext@v0.2.0", self.fake.body)

    def test_初回の添付に失敗しても次の実行でやり直す(self):
        self.fake.fail = "upload"
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_main()
        self.fake.fail = None
        self.run_main()
        self.assertEqual(self.fake.assets, {"ext-v0.1.0.zip", "local-v1.0.0.zip"})

    def test_Releaseを一時的に読めないときは何も変えずに止まる(self):
        self.run_main()
        before = (self.fake.body, set(self.fake.assets))
        for error in ("Server Error (HTTP 502)", "API rate limit exceeded (HTTP 403)", "error connecting to api.github.com"):
            with self.subTest(error):
                self.fake.api_error = error
                with self.assertRaises(SystemExit) as stopped:
                    self.run_main()
                self.assertIn(error, str(stopped.exception))
                self.assertEqual((self.fake.body, self.fake.assets), before)

    def test_Releaseがないスキルは飛ばし残りを集める(self):
        self.fake.api_error = "Not Found (HTTP 404)"
        self.assertEqual(self.run_main(), 0)
        self.assertEqual(self.fake.assets, {"local-v1.0.0.zip"})
        self.assertIn("ext@-", self.fake.body)


if __name__ == "__main__":
    unittest.main()
