#!/usr/bin/env python3
"""写真（または無地の背景）の上に、細長いかな・広い字間の白い文字を載せて、サムネイルを1枚作る。

使い方:
    python3 thumb.py 出力.png --photo 写真.jpg --text-at top --subject-edge 0.45 --upright 0.1,0,0.11,0.9 --title '記事の題' --sub '題を補う一言'

Pillowが要る。フォントは、同梱のM PLUS 1p（SIL Open Font License、assets/OFL.txt）を使う。
"""
import argparse
import math
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
except ImportError:
    sys.exit("Pillowがない。使う人に確かめてから、仮想環境に pip install pillow で入れる")

FONT = Path(__file__).resolve().parents[1] / "assets/MPLUS1p-Medium.ttf"


def narrow(c):
    """文字の横幅を縮める割合。かなを漢字より細くして、縦長に見せる。"""
    if "\u3041" <= c <= "\u30ff" or c in "、。":
        return 0.68
    return 1.0 if c.isascii() else 0.80


def draw_line(text, font_path, size, space):
    """1行を、白で塗るためのマスクにして返す。spaceは字間（文字の大きさに対する割合）。"""
    font, big, tracking = ImageFont.truetype(str(font_path), size), size * 2, round(size * space)
    missing, parts = bytes(font.getmask("\uffff")), []
    for c in text:
        if c.isspace():
            parts.append((None, size // 3))
            continue
        if bytes(font.getmask(c)) == missing:
            sys.exit(f"フォントにない文字: {c}")
        cell = Image.new("L", (big, big))
        ImageDraw.Draw(cell).text((size // 2, big * 3 // 4), c, font=font, fill=255, anchor="ls")
        cell = cell.resize((max(1, int(big * narrow(c))), big), Image.LANCZOS)
        x0, _, x1, _ = cell.getbbox()
        parts.append((cell.crop((x0, 0, x1, big)), x1 - x0))
    mask, x = Image.new("L", (sum(w for _, w in parts) + tracking * (len(parts) - 1), big)), 0
    for cell, w in parts:
        if cell:
            mask.paste(cell, (x, 0))
        x += w + tracking
    return mask.crop((0, mask.getbbox()[1], mask.width, mask.getbbox()[3]))


def fit(text, font_path, width, largest, smallest, space):
    """幅の9割に収まる、いちばん大きい文字で描く。読める大きさで収まらなければ止める。"""
    for size in range(largest, smallest - 1, -2):
        mask = draw_line(text, font_path, size, space)
        if mask.width <= width * 0.9:
            return mask, size
    sys.exit(f"読める大きさでは入らないので、短くする: {text}")


def upright_line(text, width, height):
    """実物では垂直な線の2点を、中心を原点とする画素の位置に直し、(中心の高さでの横位置, 傾き)を返す。"""
    try:
        x1, y1, x2, y2 = (float(v) for v in text.split(","))
    except ValueError:
        sys.exit("--uprightは、x1,y1,x2,y2の4つの数で渡す")
    if not all(0 <= v <= 1 for v in (x1, y1, x2, y2)):
        sys.exit("--uprightは、写真の幅と高さに対する0〜1の割合で渡す")
    x1, x2 = (x1 - 0.5) * width, (x2 - 0.5) * width
    y1, y2 = (y1 - 0.5) * height, (y2 - 0.5) * height
    if y1 == y2 or abs((x2 - x1) / (y2 - y1)) > math.tan(math.radians(10)):
        sys.exit(f"{text} は10度を超えて傾いている。実物で垂直な線を選び直す")
    lean = (x2 - x1) / (y2 - y1)
    return x1 - lean * y1, lean


def straighten(im, lines):
    """実物で垂直な線が垂直になるように写真を直し、空いた角が入らない範囲で切り抜く。

    カメラが横に傾くと、どの線も同じだけ傾く。上下を向くと、左右の端の線ほど大きく傾く。
    そこで、傾きを横位置の一次式とみて、切片を回転（t）、係数を上下のすぼまり（b）として両方を直す。
    直した画像と、元の写真での縦の割合を直した後の割合に変える関数を返す。
    """
    w, h = im.size
    points = [upright_line(text, w, h) for text in lines]
    mx = sum(c for c, _ in points) / len(points)
    my = sum(m for _, m in points) / len(points)
    # 1本だけ、または線どうしが近いときは、すぼまりがわからないので回転だけにする
    wide = max(c for c, _ in points) - min(c for c, _ in points) > w * 0.25
    b = sum((c - mx) * (m - my) for c, m in points) / sum((c - mx) ** 2 for c, _ in points) if wide else 0.0
    t = my - b * mx
    s = math.hypot(t, 1)
    b /= s

    def back(x, y):
        q = 1 - b * y
        return (x + t * y) / (s * q), (y - t * x) / (s * q)

    def forward(x, y):
        x, y = (x - t * y) / s, (t * x + y) / s
        return x / (1 + b * y), y / (1 + b * y)

    def inside(k):
        corners = [back(x * k * w / 2, y * k * h / 2) for x in (-1, 1) for y in (-1, 1)]
        return all(abs(x) <= w / 2 - 1 and abs(y) <= h / 2 - 1 for x, y in corners)

    low, high = 0.5, 1.2
    if not inside(low):
        sys.exit("直すと写真の半分以上が切れるので、線を選び直すか、別の写真を使う")
    for _ in range(30):
        mid = (low + high) / 2
        low, high = (mid, high) if inside(mid) else (low, mid)
    w2, h2 = int(w * low), int(h * low)
    # 直した後の画素から元の画素を求める式を、Pillowに渡す8つの係数にする
    n = 1 + b * h2 / 2
    x0, y0, e = -w2 / 2, -h2 / 2, -b / n
    data = (1 / s / n, t / s / n + e * w / 2, (x0 + t * y0) / s / n + w / 2,
            -t / s / n, 1 / s / n + e * h / 2, (y0 - t * x0) / s / n + h / 2, 0.0, e)
    print(f"傾きの補正: 時計回りに{math.degrees(math.atan(t)):+.2f}度、"
          f"上下のすぼまりは{'直した' if wide else '直していない'}、元の{low:.0%}を残した")
    im = im.transform((w2, h2), Image.PERSPECTIVE, data, Image.BICUBIC)
    return im, lambda y: forward(0, (y - 0.5) * h)[1] / h2 + 0.5


def place_photo(path, width, height, edge, text_at, upright, ratio):
    """傾きを直し、主役の端（文字の側）が、文字との境目に来るように切り抜く。ほかの加工はしない。"""
    border = ratio if text_at == "top" else 1 - ratio
    edge = border if edge is None else edge
    src = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if upright:
        src, moved = straighten(src, upright)
        edge = moved(edge)
    scale = max(width / src.width, height / src.height)
    src = src.resize((max(width, round(src.width * scale)), max(height, round(src.height * scale))), Image.LANCZOS)
    want = round(edge * src.height - height * border)
    top = min(max(want, 0), src.height - height)
    if abs(top - want) > height * 0.03:
        actual = (edge * src.height - top) / height
        result = "主役に文字が重なる" if (actual < border) == (text_at == "top") else "文字と主役の間が空く"
        print(f"注意: 主役の端が、上から{border:.0%}ではなく{actual:.0%}になり、{result}。写真の余白が足りない")
    left = (src.width - width) // 2
    return src.crop((left, top, left + width, top + height))


def main():
    p = argparse.ArgumentParser(description="サムネイルを1枚作る")
    p.add_argument("out", help="出力するPNG")
    p.add_argument("--title", required=True, help="メインコピー（1行）")
    p.add_argument("--sub", default="", help="メインコピーの上の小さい行")
    p.add_argument("--latin", default="", help="メインコピーの下の小さい英字の行")
    p.add_argument("--photo", help="写真。なければ無地の背景にする")
    p.add_argument("--text-at", choices=["top", "bottom"], default="top", help="文字を置く側")
    p.add_argument("--subject-edge", type=float,
                   help="写真の中の、主役の端の位置。上から0〜1。文字が上なら主役の上端、下なら下端")
    p.add_argument("--upright", action="append", metavar="X1,Y1,X2,Y2",
                   help="実物で垂直な線の上の2点。左上から0〜1。線の数だけ繰り返す")
    p.add_argument("--ratio", type=float, help="文字に使う高さの割合。既定は、写真があれば0.4、なければ0.6")
    p.add_argument("--size", default="1280x670", help="幅x高さ")
    p.add_argument("--background", default="#20262B", help="写真がないときの背景の色")
    p.add_argument("--font", default=str(FONT), help="ほかのフォントを使うときのファイル")
    a = p.parse_args()
    if not a.title.strip():
        sys.exit("メインコピーが空")
    if a.photo and Path(a.photo).resolve() == Path(a.out).resolve():
        sys.exit("出力が元の写真と同じファイルになっている")
    if not Path(a.font).exists():
        sys.exit(f"フォントのファイルがない: {a.font}")
    width, height = map(int, a.size.lower().split("x"))
    ratio = a.ratio or (0.4 if a.photo else 0.6)
    band = int(height * ratio)

    if a.photo:
        im = place_photo(a.photo, width, height, a.subject_edge, a.text_at, a.upright, ratio)
    else:
        im = Image.new("RGB", (width, height), a.background)

    # 行ごとの文字の大きさ（最大、最小）と字間は、文字に使う高さからの割合で決める
    rows = []
    if a.sub.strip():
        rows.append(fit(a.sub, a.font, width, int(band * 0.127), int(band * 0.09), 0.40))
    rows.append(fit(a.title, a.font, width, int(band * 0.46), int(band * 0.24), 0.21))
    if a.latin.strip():
        rows.append(fit(a.latin, a.font, width, int(band * 0.09), int(band * 0.065), 0.25))
    gap = int(band * 0.085)
    total = sum(m.height for m, _ in rows) + gap * (len(rows) - 1)
    # 写真があれば文字の側の帯の中央に、なければ全体の中央に置く
    start, room = (height - band if a.text_at == "bottom" else 0, band) if a.photo else (0, height)
    y = start + (room - total) // 2
    if y - start < height * 0.03:
        sys.exit("文字が高さに入らないので、小さい行を1つ減らす")
    text = Image.new("L", (width, height))
    for mask, _ in rows:
        text.paste(mask, ((width - mask.width) // 2, y))
        y += mask.height + gap
    if a.photo:
        # 写真そのものは加工せず、文字のまわりにだけ薄い影をつけて読めるようにする
        for radius, strength in ((height * 0.018, 1.1), (height * 0.004, 0.6)):
            shadow = text.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, int(v * strength)))
            im.paste("black", (0, 0), shadow)
    im.paste("white", (0, 0), text)
    # 新しい画像に写して、撮影場所などの写真の情報を持ち込まない
    out = Image.new("RGB", (width, height))
    out.paste(im)
    out.save(a.out)
    print(a.out, "文字の大きさ:", [size for _, size in rows])


if __name__ == "__main__":
    main()
