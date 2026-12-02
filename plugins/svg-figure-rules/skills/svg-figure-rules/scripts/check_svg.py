#!/usr/bin/env python3
"""SVGの図が svg-figure-rules のルールに沿っているかを、機械で検査する。

使い方:
    python3 check_svg.py <SVGのパス>...

見るもの:
    - キャンバス: viewBox の幅が1200、最初の図形が白い背景の rect（.background）
    - 読み上げ: ルートの role="img"、aria-labelledby、<title>、<desc>
    - 色: <style> の色が #ffffff、#000000、#9a9a9a（と none）だけ
    - 線: <style> の stroke-width が 1.5、2、3 のどれか
    - 文字: <style> の font-size が 26px か 32px、<tspan> の dy が 0 か 36
    - 書き方: 要素に fill、stroke、font-size などを直接書かない。使うクラスは <style> で定義する
    - はみ出し: 文字の幅を見積もり、キャンバスの外に出そうな行を「注意」として出す（目安）

Python の標準ライブラリだけで書く。

終了コード:
    0 誤りなし（注意はあってもよい） / 1 誤りあり / 2 引数の誤りか、XMLとして読めない
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from xml.parsers import expat

SVG_NS = "http://www.w3.org/2000/svg"
CANVAS_WIDTH = 1200
OUTER_MARGIN_X = 12
ALLOWED_COLORS = {"#ffffff", "#000000", "#9a9a9a", "none"}
ALLOWED_STROKE_WIDTHS = {"1.5", "2", "3"}
ALLOWED_FONT_SIZES = {"26px", "32px"}
ALLOWED_DY = {"0", "36"}
# 見た目を決める属性。<style> のクラスで指定し、要素には直接書かない
PRESENTATION_ATTRS = {
    "fill",
    "stroke",
    "stroke-width",
    "stroke-dasharray",
    "font-size",
    "font-weight",
    "font-family",
    "color",
    "opacity",
}
# ルートの style 属性に書いてよい、表示の大きさだけを決める指定（画面の幅に合わせて縮めるため）
ROOT_STYLE_PROPS = {"max-width", "width", "height"}
SHAPES = {"rect", "circle", "ellipse", "line", "polyline", "polygon", "path", "text", "image", "use"}


@dataclass
class Node:
    tag: str
    attrs: dict[str, str]
    line: int
    parent: Node | None = None
    children: list[Node] = field(default_factory=list)
    text: str = ""


def local(name: str) -> str:
    """名前空間を外したタグ名か属性名を返す。"""
    return name.split(" ")[-1] if " " in name else name.split("}")[-1]


def parse(path: str) -> Node:
    """SVGを読み、行番号つきの木にする。"""
    parser = expat.ParserCreate(namespace_separator=" ")
    root: list[Node] = []
    stack: list[Node] = []

    def start(name: str, attrs: dict[str, str]) -> None:
        node = Node(local(name), {local(k): v for k, v in attrs.items()}, parser.CurrentLineNumber)
        if stack:
            node.parent = stack[-1]
            stack[-1].children.append(node)
        else:
            root.append(node)
        stack.append(node)

    def end(_name: str) -> None:
        stack.pop()

    def chars(data: str) -> None:
        if stack:
            stack[-1].text += data

    parser.StartElementHandler = start
    parser.EndElementHandler = end
    parser.CharacterDataHandler = chars
    with open(path, "rb") as f:
        parser.ParseFile(f)
    return root[0]


def walk(node: Node):
    yield node
    for child in node.children:
        yield from walk(child)


def css_rules(style_text: str) -> list[tuple[str, dict[str, str]]]:
    """<style> の中身を、セレクタと宣言の組に分ける。コメントは外す。"""
    text = re.sub(r"/\*.*?\*/", "", style_text, flags=re.S)
    rules = []
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
        decls = {}
        for decl in body.split(";"):
            if ":" in decl:
                key, value = decl.split(":", 1)
                decls[key.strip().lower()] = value.strip()
        rules.append((selector.strip(), decls))
    return rules


def text_width(text: str, font_size: float) -> float:
    """文字列の幅の目安。和文は1文字が文字の大きさと同じ、半角はその約0.58倍とみなす。"""
    width = 0.0
    for ch in text:
        width += font_size * (0.58 if ord(ch) < 0x2E80 else 1.0)
    return width


def translate_x(node: Node) -> float:
    """祖先の <g transform="translate(x y)"> による横のずれを足し合わせる。"""
    total = 0.0
    current = node.parent
    while current is not None:
        m = re.search(r"translate\(\s*(-?[\d.]+)", current.attrs.get("transform", ""))
        if m:
            total += float(m.group(1))
        current = current.parent
    return total


def check(path: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    root = parse(path)
    if root.tag != "svg":
        return [f"1行: ルート要素が <svg> でない（<{root.tag}>）"], warnings

    # キャンバス
    view_box = root.attrs.get("viewBox", "").replace(",", " ").split()
    if len(view_box) != 4 or view_box[2] != str(CANVAS_WIDTH):
        errors.append(f"{root.line}行: viewBox の幅を {CANVAS_WIDTH} にする（今は「{root.attrs.get('viewBox', 'なし')}」）")
    width = root.attrs.get("width")
    if width not in (None, str(CANVAS_WIDTH), "100%"):
        errors.append(f"{root.line}行: width は {CANVAS_WIDTH} にする（今は「{width}」）")
    root_style = root.attrs.get("style")
    if root_style:
        props = {d.split(":", 1)[0].strip() for d in root_style.split(";") if ":" in d}
        extra = props - ROOT_STYLE_PROPS
        if extra:
            errors.append(f"{root.line}行: ルートの style には大きさの指定だけを書く（{', '.join(sorted(extra))}）")

    # 読み上げ
    if root.attrs.get("role") != "img":
        errors.append(f'{root.line}行: ルートに role="img" を付ける')
    if not root.attrs.get("aria-labelledby"):
        errors.append(f"{root.line}行: ルートに aria-labelledby を付ける")
    for tag in ("title", "desc"):
        if not any(child.tag == tag and child.text.strip() for child in root.children):
            errors.append(f"{root.line}行: <{tag}> を書く")

    # 背景：最初に描く図形が .background の rect
    first_shape = next(
        (n for n in walk(root) if n.tag in SHAPES and not any(a.tag in ("defs", "marker") for a in ancestors(n))),
        None,
    )
    if first_shape is None or first_shape.tag != "rect" or "background" not in first_shape.attrs.get("class", "").split():
        line = first_shape.line if first_shape else root.line
        errors.append(f'{line}行: 最初に描く図形を、図全体の白い背景の <rect class="background"> にする')

    # <style> の値
    defined: set[str] = set()
    font_sizes: dict[str, float] = {}
    for node in walk(root):
        if node.tag != "style":
            continue
        for selector, decls in css_rules(node.text):
            classes = re.findall(r"\.([\w-]+)", selector)
            defined.update(classes)
            for key, value in decls.items():
                v = value.lower()
                if key in ("fill", "stroke", "color") and v not in ALLOWED_COLORS:
                    errors.append(f"{node.line}行: {selector} の {key} は白・黒・灰色（#9a9a9a）だけにする（今は「{value}」）")
                if key == "stroke-width" and v not in ALLOWED_STROKE_WIDTHS:
                    errors.append(f"{node.line}行: {selector} の stroke-width は 1.5、2、3 のどれかにする（今は「{value}」）")
                if key == "font-size":
                    if v not in ALLOWED_FONT_SIZES:
                        errors.append(f"{node.line}行: {selector} の font-size は 26px か 32px にする（今は「{value}」）")
                    for cls in classes:
                        font_sizes[cls] = float(re.sub(r"[^\d.]", "", v) or 26)

    # 要素の書き方
    used: dict[str, int] = {}
    for node in walk(root):
        for attr in sorted(PRESENTATION_ATTRS & node.attrs.keys()):
            errors.append(f"{node.line}行: <{node.tag}> に {attr} を直接書かず、<style> のクラスで指定する")
        if "style" in node.attrs and node is not root:
            errors.append(f"{node.line}行: <{node.tag}> に style を書かず、<style> のクラスで指定する")
        for cls in node.attrs.get("class", "").split():
            used.setdefault(cls, node.line)
        if node.tag == "tspan" and "dy" in node.attrs and node.attrs["dy"] not in ALLOWED_DY:
            errors.append(f'{node.line}行: <tspan> の dy は "0" か "36" にする（今は「{node.attrs["dy"]}」）')
    for cls, line in used.items():
        if cls not in defined:
            errors.append(f"{line}行: クラス「{cls}」が <style> で定義されていない")

    # はみ出しの目安：テキストの各行の幅を見積もり、キャンバスの外側の余白より外に出るものを注意する
    for node in walk(root):
        if node.tag != "text":
            continue
        size = next((font_sizes[c] for c in node.attrs.get("class", "").split() if c in font_sizes), 26.0)
        anchor = node.attrs.get("text-anchor", "start")
        lines = [(t, t.text.strip()) for t in node.children if t.tag == "tspan"] or [(node, node.text.strip())]
        for owner, content in lines:
            try:
                x = float(owner.attrs.get("x", node.attrs.get("x", "0"))) + translate_x(node)
            except ValueError:
                continue
            w = text_width(content, size)
            left = {"start": x, "middle": x - w / 2, "end": x - w}.get(anchor, x)
            if left < OUTER_MARGIN_X or left + w > CANVAS_WIDTH - OUTER_MARGIN_X:
                warnings.append(f"{owner.line}行: 「{content[:20]}」がキャンバスの外にはみ出しそう（幅の目安 {w:.0f}px）")
    return errors, warnings


def ancestors(node: Node):
    current = node.parent
    while current is not None:
        yield current
        current = current.parent


def main(argv: list[str]) -> int:
    if not argv:
        print("使い方: python3 check_svg.py <SVGのパス>...", file=sys.stderr)
        return 2
    status = 0
    for path in argv:
        try:
            errors, warnings = check(path)
        except (OSError, expat.ExpatError) as e:
            print(f"{path}: 読めない（{e}）", file=sys.stderr)
            return 2
        print(f"{path}: 誤り {len(errors)}件、注意 {len(warnings)}件")
        for message in errors:
            print(f"  誤り {message}")
        for message in warnings:
            print(f"  注意 {message}")
        if errors:
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
