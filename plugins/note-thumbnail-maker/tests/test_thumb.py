"""thumb.pyのテスト。画像を作るテストは、Pillowがある環境だけで動く。"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/note-thumbnail-maker"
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
    def photo(self, width, height, top, bottom=1):
        """灰色の地の、topからbottomまでが赤い写真を、撮影情報つきで作る。"""
        from PIL import Image

        im = Image.new("RGB", (width, height), "#808080")
        im.paste("#ff0000", (0, round(height * top), width, round(height * bottom)))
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
        done = self.run_script("--title", "記事の題を1行で書く", "--sub", "題を補う一言", "--latin", "CATEGORY",
                               "--photo", self.photo(1200, 1600, 0.5), "--subject-edge", 0.5)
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

    def test_文字が下なら主役の下端が上から6割の高さに来る(self):
        done = self.run_script("--title", "記事の題を1行で書く", "--sub", "題を補う一言", "--text-at", "bottom",
                               "--photo", self.photo(1200, 1600, 0, 0.5), "--subject-edge", 0.5)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("注意", done.stdout)
        im = self.opened()
        last_red = max(y for y in range(670) if im.getpixel((5, y))[0] - im.getpixel((5, y))[1] > 60)
        self.assertAlmostEqual(last_red / 670, 0.6, delta=0.01)
        white = [y for y in range(670) for x in range(0, 1280, 4) if min(im.getpixel((x, y))) > 240]
        self.assertGreater(min(white), last_red)

    def test_文字から離れた所の色を変えない(self):
        from PIL import Image

        path = self.box / "color.png"
        Image.new("RGB", (1280, 670), (200, 180, 90)).save(path)
        done = self.run_script("--title", "題名", "--photo", path)
        self.assertEqual(done.returncode, 0, done.stderr)
        im = self.opened()
        for x, y in ((0, 0), (1279, 0), (640, 400), (0, 669), (1279, 669)):
            self.assertEqual(im.getpixel((x, y)), (200, 180, 90))

    def test_写真の撮影情報を持ち込まない(self):
        self.run_script("--title", "題名", "--photo", self.photo(1200, 1600, 0.5), "--subject-edge", 0.5)
        self.assertFalse(self.opened().getexif())

    def test_余白が足りない写真では注意を出す(self):
        done = self.run_script("--title", "題名", "--photo", self.photo(1280, 670, 0.1), "--subject-edge", 0.1)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("40%ではなく10%になり、主役に文字が重なる", done.stdout)
        done = self.run_script("--title", "題名", "--photo", self.photo(1280, 670, 0, 0.9), "--subject-edge", 0.9,
                               "--text-at", "bottom")
        self.assertIn("60%ではなく90%になり、主役に文字が重なる", done.stdout)

    def test_写真がなくても大きさを変えて作れる(self):
        done = self.run_script("--title", "題名", "--size", "1200x630")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.opened().size, (1200, 630))

    def test_長すぎる題名とフォントにない文字では画像を作らない(self):
        for title, message in (("あ" * 40, "短くする"), ("題の🍳", "フォントにない文字"), (" ", "空")):
            with self.subTest(title=title):
                done = self.run_script("--title", title)
                self.assertEqual(done.returncode, 1)
                self.assertIn(message, done.stderr)
                self.assertFalse(self.out.exists())

    def leaning_photo(self, turn, squeeze):
        """実物で垂直な3本の黒い線が、カメラの傾き（turn）と上下の向き（squeeze）で傾いて写った写真を作る。"""
        from PIL import Image, ImageDraw

        width, height = 1600, 838
        im = Image.new("RGB", (width, height), "white")
        lines = []
        for center in (-500, 100, 500):
            lean = turn + squeeze * center / width
            top, bottom = (width / 2 + center + lean * y for y in (-height / 2, height / 2))
            ImageDraw.Draw(im).line([(top, 0), (bottom, height)], fill="black", width=8)
            lines.append(f"{top / width},0,{bottom / width},1")
        path = self.box / "leaning.png"
        im.save(path)
        return path, lines

    def line_shifts(self):
        """できた画像の上の端と下の端で、黒い線の横位置が何pxずれたかを返す。"""
        im = self.opened().convert("L")
        found = []
        for y in (2, 667):
            black = [x for x in range(1280) if im.getpixel((x, y)) < 128]
            groups = [[black[0]]]
            for x in black[1:]:
                if x - groups[-1][-1] > 1:
                    groups.append([])
                groups[-1].append(x)
            found.append([sum(g) / len(g) for g in groups])
        self.assertEqual([len(f) for f in found], [3, 3])
        return [abs(a - b) for a, b in zip(*found)]

    def test_カメラの傾きと上下の向きの両方を直す(self):
        for turn, squeeze in ((0.05, 0), (-0.05, 0), (0, 0.12), (0.03, -0.12)):
            with self.subTest(turn=turn, squeeze=squeeze):
                path, lines = self.leaning_photo(turn, squeeze)
                uprights = [v for line in lines for v in ("--upright", line)]
                done = self.run_script("--title", "題名", "--photo", path, *uprights)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("すぼまりは直した", done.stdout)
                # 空いた角が入ると黒い画素が増え、線の数が合わなくなる
                self.assertLess(max(self.line_shifts()), 1.5)

    def test_線が1本なら回転だけを直す(self):
        path, lines = self.leaning_photo(0.05, 0)
        done = self.run_script("--title", "題名", "--photo", path, "--upright", lines[1])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("すぼまりは直していない", done.stdout)
        self.assertLess(max(self.line_shifts()), 1.5)

    def test_垂直ではない線や読めない値では止まる(self):
        photo = self.photo(1000, 1000, 0.5)
        for line, message in (("0,0.5,1,0.5", "選び直す"), ("0.2,0,0.5,1", "選び直す"), ("0,0,1", "4つの数"),
                              ("10,20,10,900", "割合")):
            with self.subTest(line=line):
                done = self.run_script("--title", "題名", "--photo", photo, "--upright", line)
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
