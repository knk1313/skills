#!/usr/bin/env python3
"""写真（または無地の背景）の上に、細長いかな・広い字間の白い文字を載せて、サムネイルを1枚作る。

使い方:
    python3 thumb.py 出力.png --photo 写真.jpg --subject-top 0.45 --level 0.2,0.46,0.8,0.44 --title 'メインコピー' --sub 'サブコピー'

Pillowが要る。フォントは、同梱のM PLUS 1p（SIL Open Font License、assets/OFL.txt）を使う。
"""
import argparse
import math
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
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


def tilt(im, points):
    """2点を通る線を、水平（垂直に近い線なら垂直）にするための、時計回りの角度を返す。"""
    try:
        x1, y1, x2, y2 = (float(v) for v in points.split(","))
    except ValueError:
        sys.exit("--levelは、x1,y1,x2,y2の4つの数で渡す")
    if not all(0 <= v <= 1 for v in (x1, y1, x2, y2)) or (x1, y1) == (x2, y2):
        sys.exit("--levelは、離れた2点の位置を、写真の幅と高さに対する0〜1の割合で渡す")
    degrees = -math.degrees(math.atan2((y2 - y1) * im.height, (x2 - x1) * im.width))
    degrees = (degrees + 45) % 90 - 45
    if abs(degrees) > 10:
        sys.exit(f"線が{abs(degrees):.1f}度も傾いているので、2点の位置を確かめる")
    return degrees


def turn(im, degrees):
    """時計回りに回し、空いた角が入らない、元と同じ縦横比の最大の範囲で切り抜く。残った割合も返す。"""
    if not degrees:
        return im, 1.0
    (w, h), r = im.size, math.radians(abs(degrees))
    keep = min(w / (w * math.cos(r) + h * math.sin(r)), h / (h * math.cos(r) + w * math.sin(r)))
    x, y = w * (1 - keep) / 2, h * (1 - keep) / 2
    im = im.rotate(-degrees, Image.BICUBIC)
    return im.crop((math.ceil(x) + 1, math.ceil(y) + 1, int(w - x) - 1, int(h - y) - 1)), keep


def place_photo(path, width, height, subject_top, level, ratio, dark):
    """傾きを直し、主役の上端が上からratioの高さに来るように切り抜いて、暗くする。"""
    src = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if level:
        degrees = tilt(src, level)
        src, keep = turn(src, degrees)
        subject_top = (subject_top - (1 - keep) / 2) / keep
        print(f"傾きの補正: 時計回りに{degrees:+.2f}度")
    scale = max(width / src.width, height / src.height)
    src = src.resize((max(width, round(src.width * scale)), max(height, round(src.height * scale))), Image.LANCZOS)
    want = round(subject_top * src.height - height * ratio)
    top = min(max(want, 0), src.height - height)
    if abs(top - want) > height * 0.03:
        actual = (subject_top * src.height - top) / height
        result = "主役に文字が重なる" if actual < ratio else "文字と主役の間が空く"
        print(f"注意: 主役の上端が、上から{ratio:.0%}ではなく{actual:.0%}になり、{result}。写真の余白が足りない")
    left = (src.width - width) // 2
    crop = src.crop((left, top, left + width, top + height))
    return Image.blend(crop, Image.new("RGB", (width, height), "#101418"), dark)


def main():
    p = argparse.ArgumentParser(description="サムネイルを1枚作る")
    p.add_argument("out", help="出力するPNG")
    p.add_argument("--title", required=True, help="メインコピー（1行）")
    p.add_argument("--sub", default="", help="メインコピーの上の小さい行")
    p.add_argument("--latin", default="", help="メインコピーの下の小さい英字の行")
    p.add_argument("--photo", help="写真。なければ無地の背景にする")
    p.add_argument("--subject-top", type=float, default=0.4, help="写真の中の主役の上端。上から0〜1")
    p.add_argument("--level", help="x1,y1,x2,y2。水平か垂直になるはずの線の上の2点。左上から0〜1")
    p.add_argument("--ratio", type=float, help="文字に使う高さの割合。既定は、写真があれば0.4、なければ0.6")
    p.add_argument("--size", default="1280x670", help="幅x高さ")
    p.add_argument("--dark", type=float, default=0.42, help="写真を暗くする度合い。0〜1")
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
        im = place_photo(a.photo, width, height, a.subject_top, a.level, ratio, a.dark)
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
    y = ((band if a.photo else height) - total) // 2
    if y < height * 0.03:
        sys.exit("文字が高さに入らないので、小さい行を1つ減らす")
    for mask, _ in rows:
        im.paste("white", ((width - mask.width) // 2, y), mask)
        y += mask.height + gap
    # 新しい画像に写して、撮影場所などの写真の情報を持ち込まない
    out = Image.new("RGB", (width, height))
    out.paste(im)
    out.save(a.out)
    print(a.out, "文字の大きさ:", [size for _, size in rows])


if __name__ == "__main__":
    main()
