"""thumb.pyのテスト。画像を作るテストは、Pillowがある環境だけで動く。"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/thumbnail-maker"
SCRIPT = SKILL / "scripts/thumb.py"
HAS_PILLOW = importlib.util.find_spec("PIL") is not None


class ThumbCase(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.box = Path(box.name)
        self.out = self.box / "out.png"

    def run_script(self, *args, env=None):
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(self.out), *map(str, args)], capture_output=True, text=True, env=env
        )


class WithoutPillowTest(ThumbCase):
    def test_Pillowがなければ入れ方を伝えて止まる(self):
        (self.box / "PIL.py").write_text("raise ImportError\n", encoding="utf-8")
        done = self.run_script("--title", "題名", env={"PYTHONPATH": str(self.box), "PYTHONIOENCODING": "utf-8"})
        self.assertEqual(done.returncode, 1)
        self.assertIn("pip install pillow", done.stderr)

    def test_フォントとライセンスを同梱している(self):
        self.assertTrue((SKILL / "assets/MPLUS1p-Medium.ttf").is_file())
        self.assertIn("SIL Open Font License", (SKILL / "assets/OFL.txt").read_text(encoding="utf-8"))


@unittest.skipUnless(HAS_PILLOW, "Pillowがない")
class ImageTest(ThumbCase):
    def photo(self, width, height, subject_top):
        """上が灰色で、subject_topから下が赤い写真を、撮影情報つきで作る。"""
        from PIL import Image

        im = Image.new("RGB", (width, height), "#808080")
        im.paste("#ff0000", (0, round(height * subject_top), width, height))
        exif = Image.Exif()
        exif[0x010E] = "secret"
        path = self.box / "photo.jpg"
        im.save(path, exif=exif)
        return path

    def opened(self):
        from PIL import Image

        with Image.open(self.out) as im:
            im.load()
            return im

    def test_主役が上から4割の高さに来て文字は重ならない(self):
        done = self.run_script("--title", "朝の10分で片づく", "--sub", "道具は3つだけ", "--latin", "MORNING",
                               "--photo", self.photo(1200, 1600, 0.5), "--subject-top", 0.5)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("注意", done.stdout)
        im = self.opened()
        self.assertEqual(im.size, (1280, 670))
        column = [im.getpixel((5, y)) for y in range(670)]
        first_red = next(y for y, (r, g, _) in enumerate(column) if r - g > 60)
        self.assertAlmostEqual(first_red / 670, 0.4, delta=0.01)
        white = [y for y in range(670) for x in range(0, 1280, 4) if min(im.getpixel((x, y))) > 240]
        self.assertTrue(white)
        self.assertLess(max(white), first_red)

    def test_写真の撮影情報を持ち込まない(self):
        self.run_script("--title", "題名", "--photo", self.photo(1200, 1600, 0.5), "--subject-top", 0.5)
        self.assertFalse(self.opened().getexif())

    def test_余白が足りない写真では注意を出す(self):
        done = self.run_script("--title", "題名", "--photo", self.photo(1280, 670, 0.1), "--subject-top", 0.1)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("40%ではなく10%になり、主役に文字が重なる", done.stdout)

    def test_写真がなくても大きさを変えて作れる(self):
        done = self.run_script("--title", "題名", "--size", "1200x630")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.opened().size, (1200, 630))

    def test_長すぎる題名とフォントにない文字では画像を作らない(self):
        for title, message in (("あ" * 40, "短くする"), ("朝の🍳", "フォントにない文字"), (" ", "空")):
            with self.subTest(title=title):
                done = self.run_script("--title", title)
                self.assertEqual(done.returncode, 1)
                self.assertIn(message, done.stderr)
                self.assertFalse(self.out.exists())

    def test_傾いた写真をまっすぐにして空いた角を入れない(self):
        from PIL import Image, ImageDraw

        for left, right in ((840, 760), (760, 840)):
            with self.subTest(left=left, right=right):
                im = Image.new("RGB", (1200, 1600), "#808080")
                ImageDraw.Draw(im).polygon([(0, left), (1200, right), (1200, 1600), (0, 1600)], fill="#ff0000")
                path = self.box / "tilted.png"
                im.save(path)
                done = self.run_script("--title", "題名", "--photo", path, "--subject-top", 0.5, "--dark", 0,
                                       "--level", f"0,{left / 1600},1,{right / 1600}")
                self.assertEqual(done.returncode, 0, done.stderr)
                made = self.opened()
                edges = [next(y for y in range(670) if made.getpixel((x, y))[1] < 60) for x in (3, 1276)]
                self.assertLessEqual(abs(edges[0] - edges[1]), 2)
                self.assertAlmostEqual(edges[0] / 670, 0.4, delta=0.01)
                for x, y in ((0, 0), (1279, 0), (0, 669), (1279, 669)):
                    self.assertGreater(made.getpixel((x, y))[0], 120)

    def test_垂直の線でも傾きを直せる(self):
        done = self.run_script("--title", "題名", "--photo", self.photo(1000, 1000, 0.5), "--level", "0.5,0,0.45,1")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("-2.86度", done.stdout)

    def test_傾きの指定がおかしければ止まる(self):
        photo = self.photo(1000, 1000, 0.5)
        for level, message in (("0,0,1,0.5", "2点の位置を確かめる"), ("0,0,1", "4つの数"), ("10,20,900,20", "割合"),
                               ("0.5,0.5,0.5,0.5", "離れた2点")):
            with self.subTest(level=level):
                done = self.run_script("--title", "題名", "--photo", photo, "--level", level)
                self.assertEqual(done.returncode, 1)
                self.assertIn(message, done.stderr)

    def test_元の写真を上書きしない(self):
        self.out = self.photo(1200, 1600, 0.5)
        before = self.out.read_bytes()
        done = self.run_script("--title", "題名", "--photo", self.out)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.out.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
