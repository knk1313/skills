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

    def test_content_below_canvas_is_reported(self):
        # 雛形の高さ（600）のまま中身を足すと、下が切れて表示される
        box = '<rect class="card" x="24" y="560" width="400" height="120" rx="5"/>'
        text = '<text class="label" x="40" y="590"><tspan x="40" dy="0">1行目</tspan><tspan x="40" dy="36">2行目</tspan></text>'
        result = run(template().replace("</svg>", f"{box}{text}</svg>"))
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("<rect> が図の外に出ている（下に 80px）", result.stdout)
        self.assertIn("「2行目」がキャンバスの下にはみ出しそう（26px）", result.stdout)
        self.assertNotIn("「1行目」", result.stdout)

    def test_moved_group_is_measured_after_the_move(self):
        box = '<g transform="translate(0 {})"><rect class="card" x="24" y="400" width="400" height="120" rx="5"/></g>'
        self.assertEqual(run(template().replace("</svg>", box.format(20) + "</svg>")).returncode, 0)
        self.assertIn("下に 20px", run(template().replace("</svg>", box.format(100) + "</svg>")).stdout)

    def test_height_must_match_in_three_places(self):
        # 図を高くするときは、viewBox、height、白い背景の3か所を直す
        taller = template().replace('viewBox="0 0 1200 600"', 'viewBox="0 0 1200 900"')
        result = run(taller)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("height は viewBox と同じ 900 にする", result.stdout)
        self.assertIn("背景が図の全体を覆っていない", result.stdout)
        fixed = taller.replace('width="1200" height="600"', 'width="1200" height="900"')
        self.assertEqual(run(fixed).returncode, 0, run(fixed).stdout)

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
