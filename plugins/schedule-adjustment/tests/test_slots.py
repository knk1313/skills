"""slots.pyのテスト。"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/schedule-adjustment/scripts/slots.py"


def event(title, start, end, **extra):
    return {"summary": title, "start": {"dateTime": start}, "end": {"dateTime": end}, **extra}


class SlotsTest(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)

    def save(self, name, data):
        path = Path(self.box.name) / name
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        return str(path)

    def run_script(self, *args):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True)

    def free(self, *args):
        done = self.run_script("free", "--from", "2030-01-07", "--to", "2030-01-07", *args)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_予定を除いた空きを曜日つきで出す(self):
        busy = self.save("a.json", {"events": [event("会議", "2030-01-07T12:00:00+09:00", "2030-01-07T13:00:00+09:00")]})
        out = self.free("--busy", busy)
        self.assertIn("1月7日（月）10:00〜12:00", out)
        self.assertIn("1月7日（月）13:00〜18:00", out)

    def test_別の時間帯の予定を日本時間に直す(self):
        busy = self.save("a.json", {"events": [event("会議", "2030-01-07T01:00:00Z", "2030-01-07T08:00:00Z")]})
        self.assertIn("17:00〜18:00", self.free("--busy", busy))

    def test_本人が辞退した予定とキャンセルは空きとみなす(self):
        me = "me@example.com"
        events = [
            event("辞退", "2030-01-07T10:00:00+09:00", "2030-01-07T18:00:00+09:00",
                  attendees=[{"email": me, "responseStatus": "declined"}]),
            event("中止", "2030-01-07T10:00:00+09:00", "2030-01-07T18:00:00+09:00", status="cancelled"),
        ]
        self.assertIn("10:00〜18:00", self.free("--busy", self.save("a.json", {"summary": me, "events": events})))

    def test_ほかの人の辞退では空きにしない(self):
        busy = event("会議", "2030-01-07T10:00:00+09:00", "2030-01-07T18:00:00+09:00",
                     attendees=[{"email": "other@example.com", "responseStatus": "declined"}])
        data = {"summary": "me@example.com", "events": [busy]}
        self.assertIn("なし", self.free("--busy", self.save("a.json", data)))

    def test_動かせる予定は分けて出す(self):
        soft = self.save("a.json", {"events": [event("仮押さえ", "2030-01-07T10:00:00+09:00", "2030-01-07T18:00:00+09:00")]})
        clear, movable = self.free("--busy", soft, "--movable-title", "仮").split("## 動かせる")
        self.assertIn("なし", clear)
        self.assertIn("仮押さえ 10:00〜18:00", movable)

    def test_全員の空きが重なる時間だけを出す(self):
        a = self.save("a.json", [{"start": "2030-01-07T10:00", "end": "2030-01-07T13:00"}])
        b = self.save("b.json", [{"start": "2030-01-07T12:00", "end": "2030-01-07T15:00"}])
        out = self.free("--also", a, "--also", b)
        self.assertIn("12:00〜13:00", out)
        self.assertNotIn("10:00", out)

    def test_予定の前後に余裕を取る(self):
        busy = self.save("a.json", {"events": [event("会議", "2030-01-07T12:00:00+09:00", "2030-01-07T13:00:00+09:00")]})
        self.assertIn("13:30〜18:00", self.free("--busy", busy, "--buffer", "30"))

    def test_終日の予定は注記にする(self):
        data = {"events": [{"summary": "旅行", "start": {"date": "2030-01-07"}, "end": {"date": "2030-01-09"}}]}
        self.assertIn("1月7日（月）〜1月8日（火） 旅行", self.free("--busy", self.save("a.json", data)))

    def test_曜日の誤りと過ぎた日付を見つける(self):
        text = self.save("t.txt", "1月8日（月）、1/9(水)、1月3日（木）、2/30（土）")
        done = self.run_script("check", "--base", "2030-01-07", text)
        self.assertEqual(done.returncode, 1)
        self.assertIn("1月8日（月）：2030年は（火）", done.stdout)
        self.assertIn("過ぎた日付", done.stdout)
        self.assertIn("ない日付", done.stdout)
        self.assertIn("4件、NG 3件", done.stdout)

    def test_年末から見た1月は翌年とみなす(self):
        text = self.save("t.txt", "1月7日（月）")
        self.assertEqual(self.run_script("check", "--base", "2029-12-25", text).returncode, 0)


if __name__ == "__main__":
    unittest.main()
