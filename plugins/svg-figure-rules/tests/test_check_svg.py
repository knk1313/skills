"""check_svg.py の検査。SKILL.md の雛形が通ること、ルールに反する図を誤りとして出すことを確かめる。

実行: python3 -m unittest discover -s plugins/svg-figure-rules/tests
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent / "skills" / "svg-figure-rules"
SCRIPT = SKILL_DIR / "scripts" / "check_svg.py"


def template() -> str:
    """SKILL.md の「8. Template」の SVG を取り出す。"""
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"```xml\n(.*?)```", text, re.S)
    assert match, "SKILL.md に xml のコードブロックがない"
    return match.group(1)


def run(svg: str) -> subprocess.CompletedProcess:
    with tempfile.NamedTemporaryFile("w", suffix=".svg", encoding="utf-8", delete=False) as f:
        f.write(svg)
    try:
        return subprocess.run([sys.executable, str(SCRIPT), f.name], capture_output=True, text=True)
    finally:
        Path(f.name).unlink()


class CheckSvgTest(unittest.TestCase):
    def test_template_passes(self):
        result = run(template())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("誤り 0件、注意 0件", result.stdout)

    def test_rule_violations_are_errors(self):
        svg = (
            template()
            .replace('class="panel" x="12"', 'class="panel" fill="red" x="12"')
            .replace("#9a9a9a", "#ff0000")
            .replace("font-size: 26px; }", "font-size: 20px; }")
        )
        result = run(svg)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("fill を直接書かず", result.stdout)
        self.assertIn("#ff0000", result.stdout)
        self.assertIn("20px", result.stdout)

    def test_overflowing_text_is_warning(self):
        svg = template().replace('x="898" y="68"', 'x="1180" y="68"')
        result = run(svg)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("はみ出しそう", result.stdout)

    def test_missing_background_and_title(self):
        svg = template().replace('<rect class="background" width="1200" height="600"/>', "")
        svg = re.sub(r"<title[^>]*>.*?</title>", "", svg)
        result = run(svg)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('<rect class="background">', result.stdout)
        self.assertIn("<title>", result.stdout)

    def test_unreadable_file(self):
        result = run("<svg")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
