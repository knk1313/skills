"""render.mjs が、データの文字列を HTML として動かさずに、そのままの文字として書き出すことを確かめる。"""
import json
import re
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

SKILL = Path(__file__).parents[1] / "skills" / "plain-ui-dataviz"
MARKUP = "</title></script><i>a & b</i><!-- <script>"


class Page(HTMLParser):
    """要素の名前の並びと、script の中身を集める。"""

    def __init__(self, html: str):
        super().__init__()
        self.tags: list[str] = []
        self.scripts: list[str] = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag == "script":
            self.scripts.append("")

    def handle_data(self, data):
        if self.cdata_elem == "script":
            self.scripts[-1] += data


def render(data: dict) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        source, output = Path(tmp) / "in.json", Path(tmp) / "out.html"
        source.write_text(json.dumps(data), encoding="utf-8")
        subprocess.run(["node", SKILL / "scripts" / "render.mjs", source, output], check=True, capture_output=True)
        return output.read_text(encoding="utf-8")


def page_data(text: str) -> dict:
    return {
        "title": text,
        "note": text,
        "blocks": [
            {"type": "stat", "label": text, "value": 1},
            {"type": "table", "label": text, "columns": [text], "rows": [[text]]},
        ],
    }


class RenderTest(unittest.TestCase):
    def test_markup_in_data_does_not_add_elements(self):
        plain, marked = Page(render(page_data("ふつうの文字"))), Page(render(page_data(MARKUP)))
        self.assertEqual(marked.tags, plain.tags)

    def test_embedded_data_reads_back_unchanged(self):
        for text in ("ふつうの文字", MARKUP):
            with self.subTest(text=text):
                data = page_data(text)
                script = Page(render(data)).scripts[0]
                embedded = re.fullmatch(r"window\.__CHART_DATA__ = (.*);", script).group(1)
                self.assertEqual(json.loads(embedded), data)

    def test_generated_script_matches_its_source(self):
        # render.mjs は renderer/ から作るファイルなので、片方だけ直すと、次に作り直したときに直しが消える
        source = (SKILL / "renderer" / "server-entry.mjs").read_text(encoding="utf-8")
        built = (SKILL / "scripts" / "render.mjs").read_text(encoding="utf-8")
        calls = re.findall(r"\.replace\((/.+?/g), (\"[^\"]*\")\)", source)
        self.assertTrue(calls)
        for call in calls:
            self.assertIn(f".replace({call[0]},{call[1]})", built)


if __name__ == "__main__":
    unittest.main()
