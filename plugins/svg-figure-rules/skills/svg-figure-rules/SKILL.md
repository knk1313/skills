---
name: "svg-figure-rules"
description: "図（フロー図、構成図、比較図、概念図、仕組みの図など）をSVGのコードで作る・直すときに使う。「図解して」「図にして」「フロー図を描いて」「構成図を作って」と頼まれたときも使う。白黒、幅1200、文字3段階、余白・線の太さ・クラス名を固定し、複数の図の見た目をそろえる。棒グラフや折れ線グラフなどのデータのグラフには使わず、datavizスキルに任せる。"
---

# SVG figure rules

Rules for SVG figures. A consistent look across figures comes first, wherever they go (papers, reports, slides, documents, etc.).

Reply in the language the user writes in.

## How to proceed

1. Read any figures already in the same document first. If their class names, values, or layout differ from these rules, ask the user whether to match them.
2. Decide the width the figure will be placed at (placed width). Use 15cm if unspecified.
3. Start from "8. Template" and draw following rules 1 to 7.
4. Do every item in "9. Final checks" before handing it over.

Make data charts (bar charts, line charts, and so on) with the dataviz skill, not this one.

`<スキルのディレクトリ>` (the skill's directory) is the absolute path of the directory containing this SKILL.md.

## 1. Canvas

- Fix the `viewBox` width at **1200**. Set the height to fit the content.
- Write the same values as the `viewBox` in `width` and `height`, and put `style="max-width: 100%; height: auto"` on the root. On a destination narrower than 1200px, the figure shrinks to fit, keeping its aspect ratio. Always think in 1200-wide coordinates.
- Check the text size after shrinking in this table.

  | Placed width | 26px (body) | 32px (heading) |
  |---|---|---|
  | 15cm | 9.2pt | 11.3pt |
  | 13cm | 8.0pt | 9.8pt |
  | 10cm | 6.1pt | 7.6pt |

- Under 13cm placed width, body text falls below 8pt. Then do not shrink the text; reduce content or split the canvas.
- First, place a full-size white `rect` (`.background`), because a transparent figure breaks on non-white backgrounds.

## 2. Color

- Draw in **white and black only**. Use `#ffffff` for fills and `#000000` for lines and text.
- Distinguish kinds by **solid or dashed, thick or thin**, not color, so black-and-white printing stays readable.
- Only elements that should recede (many edges, tick lines, etc.) may use thin (1.5) gray (`#9a9a9a`) lines. This is the only gray.

## 3. Text

- Use the `text` font setting in "8. Template" across all figures.
- Use only these three sizes.

  | Class | Size | Weight | Use |
  |---|---|---|---|
  | `.title` | 32px | 700 | Panel headings |
  | `.label` | 26px | Regular | Body, node names, legend, numbers |
  | `.label-strong` | 26px | 700 | Subheadings within body text, words or symbols to emphasize |

- Do not make body text smaller than 26px.
- Build multiple lines with `<tspan>`s inside `<text>`. Use `dy="0"` for line 1 and `dy="36"` from line 2 on, and write the same `x` on each `<tspan>`. Keep line spacing at **36px** (about 1.4 times 26px).
- Put one half-width space between Japanese text and alphanumerics (examples: 「API から」「LLM による」). Packed small text is hard to read, so figures always do this.
- Break lines by hand so each line fits the inner width of its box. Estimate 26px per character for 26px Japanese and about 15px per half-width alphanumeric. SVG does not auto-wrap, so render and check for overflow.

## 4. Margins and layout

Values are for a width of 1200px.

| Place | Value |
|---|---|
| Outer margin of the figure | 12px left and right, 24px top and bottom |
| Between panels (no arrow between) | 16px |
| Between panels (with a flow arrow between) | 32px (arrow is 24px) |
| Baseline of the panel heading | 44px below the panel top. Centered (`text-anchor="middle"`) |
| Start of panel content | 64px below the panel top |
| Box placed inside a panel | 12px inside the panel edge |
| Text in a box | 16px inside the box's left edge |
| Between vertically stacked boxes | 12px |
| Between legend rows | 40px |

- Give side-by-side panels **equal widths**. The width is `(1200 − 24 − 間隔 × (枚数 − 1)) / 枚数` (間隔 = gap, 枚数 = panel count). Round down and add the remainder to the right margin.

  | Panels | Gap 16px (no arrow) | Gap 32px (with arrow) |
  |---|---|---|
  | 2 | 580px | 572px |
  | 3 | 381px | 370px |
  | 4 | 282px | 270px |

- Make the reading flow left to right and top to bottom (input → process → output, figure → explanation, and so on).
- In figures without panels (such as a single flowchart), use the same values for the outer margin and the inner margins of boxes and text.

## 5. Line width and corner radius

Use only "thin 1.5", "normal 2", and "thick 3". Do not add levels: 0.2 to 0.4 differences vanish when shrunk.

| Element | Class | Line width | Corner radius (`rx`) |
|---|---|---|---|
| Panel | `.panel` | 1.5 | 10 |
| Box or card inside a panel | `.card` | 2 | 5 |
| Callout | `.callout` | 2 | ― |
| Node circle | `.node` | 2 | ― |
| Large box to emphasize (a central mechanism, etc.) | `.emphasis` | 3 | 14 |
| Arrow for the main flow or a certain relation (solid) | `.flow` | 3 | ― |
| Arrow for a supplementary, uncertain, or inferred relation (dashed) | `.flow-dashed` | 3, `stroke-dasharray: 10 8` | ― |
| Guide line (reference line, divider, etc.) | `.guide` | 1.5, `stroke-dasharray: 4 4` | ― |
| Receding line | `.muted` | 1.5 (`#9a9a9a`) | ― |

- Give dashed lines the same width as solid lines.
- Show the meaning of solid and dashed in a legend in each figure. Within one document, give the same line style the same meaning.
- Draw callouts with `path`, with the tail at the lower left pointing down.
- Stop arrow lines short of the target box by the arrowhead's share, or the arrowhead bites into the border. The template's arrowhead extends about 1.3px past the line end, so end the line 3px before the target box's coordinate (example: if the box's left edge is `x="400"`, stop a horizontal arrow at `x2="397"`).

## 6. How to write the code

- Put `role="img"` and `aria-labelledby` on the root element, and write `<title>` (the figure's name) and `<desc>` (what the figure shows).
- Specify all appearance with **classes** in `<style>`. Do not write `fill` or `stroke` directly on individual elements.
- Use the class names in the tables of "5. Line width and corner radius" and "3. Text". Add a class only when a new kind of element is needed, and give an added class the same name and values in all figures of the document.
- Wrap each unit of meaning in `<g id="...">`. Use English kebab case for ids (`panel-input`, `edge-a-b`, `legend`, and so on).
- Just before each group, write a **comment in Japanese** saying what it draws.
- To shift a unit, add `transform="translate(x y)"` to the `<g>` instead of rewriting inner coordinates, and give the reason in a comment.

## 7. Legend

- Put a legend on figures that use two or more line styles or box types.
- Gather the legend below the figure or at the lower right, with a line sample (60px long) beside its `.label` description.

## 8. Template

An example with two panels side by side.

```xml
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 1200 600"
     width="1200" height="600"
     style="max-width: 100%; height: auto"
     role="img" aria-labelledby="figure-title figure-description">
  <title id="figure-title">図の名前</title>
  <desc id="figure-description">
    図が何を示すかの説明。
  </desc>

  <style>
    text {
      font-family: "Noto Sans JP", "Hiragino Sans", "Yu Gothic", sans-serif;
    }
    .background { fill: #ffffff; }
    .panel { fill: #ffffff; stroke: #000000; stroke-width: 1.5; }
    .card { fill: #ffffff; stroke: #000000; stroke-width: 2; }
    .callout { fill: #ffffff; stroke: #000000; stroke-width: 2; }
    .emphasis { fill: #ffffff; stroke: #000000; stroke-width: 3; }
    .node { fill: #ffffff; stroke: #000000; stroke-width: 2; }
    .title { fill: #000000; font-size: 32px; font-weight: 700; }
    .label { fill: #000000; font-size: 26px; }
    .label-strong { fill: #000000; font-size: 26px; font-weight: 700; }
    .flow { fill: none; stroke: #000000; stroke-width: 3; marker-end: url(#arrow-black); }
    .flow-dashed { fill: none; stroke: #000000; stroke-width: 3; stroke-dasharray: 10 8; marker-end: url(#arrow-black); }
    .guide { fill: none; stroke: #000000; stroke-width: 1.5; stroke-dasharray: 4 4; }
    .muted { fill: none; stroke: #9a9a9a; stroke-width: 1.5; }
    .marker { fill: #000000; }
  </style>

  <defs>
    <marker id="arrow-black" viewBox="0 0 10 10"
            refX="9" refY="5" markerWidth="13" markerHeight="13"
            orient="auto" markerUnits="userSpaceOnUse">
      <path class="marker" d="M 0 0 L 10 5 L 0 10 Z"/>
    </marker>
  </defs>

  <!-- 図全体の白背景 -->
  <g id="figure-background">
    <rect class="background" width="1200" height="600"/>
  </g>

  <!-- 左パネル：〇〇 -->
  <g id="panel-left">
    <rect class="panel" x="12" y="24" width="580" height="552" rx="10"/>
    <text class="title" x="302" y="68" text-anchor="middle">見出し</text>
  </g>

  <!-- 右パネル：〇〇 -->
  <g id="panel-right">
    <rect class="panel" x="608" y="24" width="580" height="552" rx="10"/>
    <text class="title" x="898" y="68" text-anchor="middle">見出し</text>
  </g>
</svg>
```

## 9. Final checks

- Check with `python3 <スキルのディレクトリ>/scripts/check_svg.py <SVGのパス>` and bring 「誤り」 (errors) to 0. 「注意」 (warnings) are estimates of text width, so verify them by rendering. In environments without Python, skip this item.
- Open it in a browser and check that text does not overflow boxes and arrowheads do not overlap nodes or boxes.
- Display it shrunk to the placed width and confirm the body text is readable.
- Confirm that the line styles in the legend can be told apart in black and white.
- Place it beside existing figures in the same document and confirm that heading positions, panel margins, line widths, and class names match.
- When converting to PDF or an image (PNG, etc.) for delivery, also open and check the converted file. Without the specified font there, a substitute changes text widths and may overflow boxes. Install the specified font in the converting environment, or outline the text (turn it into shapes) before converting.
