"""skill_repo.py のテスト。標準ライブラリと git だけで動く。"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "create-skills" / "scripts"))
import skill_repo  # noqa: E402

README = """# skills

```text
/plugin install old@knk1313-skills
```

### 日常系

| スキル | 内容 |
| --- | --- |
| [old](https://github.com/knk1313/old) | 古いもの |

## スキルを足すとき
"""


class SkillRepoTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.skill = self.tmp / "sample-skill"
        self.skill.mkdir()
        (self.skill / "SKILL.md").write_text('---\nname: "sample-skill"\ndescription: "試すときに使う"\n---\n\n# x\n')
        self.catalog = self.tmp / "skills"
        old = {"name": "old", "source": {"source": "github", "repo": "knk1313/old"}, "description": "古いもの"}
        skill_repo.write_json(
            self.catalog / ".claude-plugin" / "marketplace.json",
            {"name": "knk1313-skills", "owner": {"name": "knk1313"}, "plugins": [old]},
        )
        (self.catalog / "README.md").write_text(README)

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = skill_repo.main([str(a) for a in args])
        return code, out.getvalue()

    def add(self, category="productivity"):
        return self.run_cli(
            "add-plugin", "--catalog", self.catalog, "--skill", self.skill, "--category", category, "--summary", "試すスキル"
        )

    def commit(self, root):
        git = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.com"]
        if not (root / ".git").exists():
            subprocess.run([*git, "init", "-q", "-b", "main"], check=True)
        subprocess.run([*git, "add", "-A"], check=True)
        subprocess.run([*git, "commit", "-qm", "x"], check=True)

    def test_内包するとカタログとREADMEに載り点検を通る(self):
        self.assertEqual(self.add()[0], 0)
        readme = (self.catalog / "README.md").read_text()
        self.assertIn("/plugin install sample-skill@knk1313-skills\n", readme)
        self.assertIn("| 古いもの |\n| [sample-skill](plugins/sample-skill) | 試す |\n", readme)
        self.commit(self.catalog)
        self.assertEqual(self.run_cli("check", self.catalog)[0], 0)

    def test_区分の見出しがなければ作る(self):
        self.assertEqual(self.add("development")[0], 0)
        self.assertIn("### 開発系\n\n| スキル | 内容 |", (self.catalog / "README.md").read_text())

    def test_二重に載せようとすると止まり何も変えない(self):
        self.add()
        before = (self.catalog / "README.md").read_text()
        self.assertEqual(self.add()[0], 2)
        self.assertEqual((self.catalog / "README.md").read_text(), before)

    def test_中身を変えて版を上げないとNGになり上げると通る(self):
        self.add()
        self.commit(self.catalog)
        plugin = self.catalog / "plugins" / "sample-skill"
        with (plugin / "skills" / "sample-skill" / "SKILL.md").open("a") as f:
            f.write("追記\n")
        code, out = self.run_cli("check", self.catalog)
        self.assertEqual(code, 1)
        self.assertIn("版が同じ", out)
        manifest = json.loads((plugin / ".claude-plugin" / "plugin.json").read_text())
        manifest["version"] = "0.1.1"
        skill_repo.write_json(plugin / ".claude-plugin" / "plugin.json", manifest)
        self.assertEqual(self.run_cli("check", self.catalog)[0], 0)

    def test_個別リポジトリの一式が点検を通る(self):
        dest = self.tmp / "repo"
        code, _ = self.run_cli("new-repo", "--dest", dest, "--skill", self.skill, "--summary", "試すスキル")
        self.assertEqual(code, 0)
        self.assertTrue((dest / ".github" / "workflows" / "release.yml").is_file())
        self.assertNotIn("{{", (dest / "README.md").read_text())
        self.commit(dest)
        code, out = self.run_cli("check", dest)
        self.assertEqual((code, "問題なし" in out), (0, True))

    def test_versionがなければNGになる(self):
        dest = self.tmp / "repo"
        self.run_cli("new-repo", "--dest", dest, "--skill", self.skill, "--summary", "試すスキル")
        path = dest / ".claude-plugin" / "plugin.json"
        data = json.loads(path.read_text())
        del data["version"]
        skill_repo.write_json(path, data)
        self.assertEqual(self.run_cli("check", dest)[0], 1)


if __name__ == "__main__":
    unittest.main()
