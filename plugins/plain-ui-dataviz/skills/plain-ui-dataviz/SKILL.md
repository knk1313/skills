---
name: "plain-ui-dataviz"
description: plain-ui（@knk1313/plain-ui）を使う画面・Artifactでグラフ、チャート、ダッシュボード、stat tile、ヒートマップなどを作る・直す前に必ず読む。plain-ui自体が持つ実際のReactチャート部品（BarChart、StatCard等）をNode/React SSRでレンダリングし、色・CVD対応テクスチャは部品側に任せる。plain-uiにない図だけ、本家datavizの手順とパレット（references/palette.md）で手組みする。plain-uiを使わない一般のグラフはdatavizを使う。
---

# Data Visualization for plain-ui

**plain-ui ships its own chart components** (`BarChart`, `StatCard`, `Card`, and
more — see `references/components.md`). Rendering through those components is
the default: it gets you the real markup, the real color assignment, and the
real colorblind-safe texture patterns `@knk1313/plain-ui` already implements —
not a hand-drawn approximation of them.

Fall back to `dataviz`'s hand-built-SVG method (`dataviz/references/color-formula.md`,
`references/palette.md`, `dataviz/scripts/validate_palette.js`) only for a chart form
plain-ui has no component for yet.

Paths that start with `dataviz/` are files of the `dataviz` skill bundled with
Claude Code, not of this one. Load that skill first and resolve them against its
base directory. If `dataviz` is not available, stay with the supported blocks
and tell the user which figure could not be built.

Write chart text (titles, labels, notes) and replies in the user's language.

## The procedure — do these in order

1. **Check what plain-ui already has.** -> `references/components.md` lists
   every chart/stat/card component in the installed package, and which of
   them this skill's renderer currently supports (`scripts/render.mjs`).
2. **If plain-ui has it: write a `blocks` JSON, not SVG.** One block per
   piece (`stat`, `bar-chart`, …) — see "Input format" below.
3. **Render it.**
   `node scripts/render.mjs <input.json> <output.html>`
   (relative to this skill's base directory). No `npm install` needed — the
   script and its CSS/JS assets are pre-built and self-contained.
4. **Publish `<output.html>` as the Artifact** (or hand back the file path if
   the surface has no Artifact tool).
5. **If plain-ui does NOT have the component you need** (a chart type not in
   `references/components.md`'s supported list, or a bespoke figure like a
   segmented bar): use `dataviz`'s method instead — pick the form
   (`dataviz/references/choosing-a-form.md`), assign and validate color by hand
   (`dataviz/references/color-formula.md`, `references/palette.md`,
   `dataviz/scripts/validate_palette.js`), build the mark in plain SVG
   (`dataviz/references/marks-and-anatomy.md`, `dataviz/references/interaction.md`), check
   against `dataviz/references/anti-patterns.md`.
6. **Render it and look at it either way.** The renderer checks nothing about
   layout or data — open or screenshot the output before calling it done.

## Input format

A JSON file with a title, an optional note, and a `blocks` array. Each block's
`type` maps to one plain-ui component:

```json
{
  "title": "ページの見出し",
  "note": "補足（データの出どころ、注記など）。省略可",
  "blocks": [
    { "type": "stat", "label": "今月の合計", "value": 43.8, "unit": "M", "trend": [8.7, 12.1, 7.2, 15.8] },
    { "type": "bar-chart", "label": "...", "description": "グラフが伝える要点を1〜2文で", "labels": ["12/2", "12/3"], "series": [{ "name": "Opus", "values": [1.8, 2.6] }], "unit": "M", "valueLabel": "トークン数", "categoryLabel": "日付" }
  ]
}
```

Block props pass straight through to the underlying plain-ui component, so
follow that component's own prop docs for required fields and writing rules
(unit formatting, series limits, etc.) — `references/components.md` links each
block type to its plain-ui doc.

**Currently supported block types:** `stat`, `bar-chart`, `line-chart`,
`area-chart`, `scatter-chart`, `radar-chart`, `funnel-chart`, `combo-chart`,
`sankey-chart`, `radial-chart`, `heatmap-chart`, `contribution-chart`,
`bar-list`, `stacked-bar`, `meter`, `table` — every plain-ui chart form, plus
a plain static table (see `references/components.md` for the full
form-to-block-type mapping, props, and the one component, `DataTable`, that's
architecturally out of scope for this renderer). Adding a plain-ui component
this list doesn't cover yet means extending the renderer — see "Extending the
renderer" below — not writing around the gap in hand-built SVG.

## Why hand-off beats hand-building, here

plain-ui's chart components already do what `dataviz`'s procedure asks for by
hand: fixed categorical color assignment, a legend with texture-pattern
swatches for CVD safety, a hover tooltip, a table-view toggle, dark-mode
tokens, accessible labeling. Re-deriving that in raw SVG only reintroduces the
bugs the component already fixed. Use the component; don't re-validate colors
it already assigns correctly on its own.

## Extending the renderer

`scripts/render.mjs` is a **generated file — don't hand-edit it.** Its source
lives in `renderer/`:

- `renderer/build-tree.mjs` — maps a block's `type` to a plain-ui component
  call. Add a `case` here for a new component.
- `renderer/server-entry.mjs` / `renderer/client-entry.mjs` — SSR and
  hydration entry points; rarely need changes.
- `renderer/build.mjs` — rebuilds all three runtime artifacts:
  `scripts/render.mjs`, `assets/client-bundle.js` (the browser bundle that
  hydrates the chart so it can measure its own width — plain-ui's chart
  components render nothing until hydrated), and `assets/plain-ui.css` (only
  the Tailwind classes the components you've wired up actually use).

To add a component: install deps once (`npm install react react-dom
@knk1313/plain-ui tailwindcss @tailwindcss/cli esbuild
@fontsource-variable/noto-sans-jp` inside `renderer/`), add the `case`, **add
a block of the new type to `renderer/sample-input.json`** (the CSS build scans
this file to decide which Tailwind classes to keep — a new component's
classes won't make it into `assets/plain-ui.css` unless a sample of it is in
there), then `node renderer/build.mjs` and copy its `out/` into `scripts/` and
`assets/`.

## Non-negotiables (when you DO hand-build SVG — step 5 above)

- Fixed categorical order, never cycled; fold a 5th series into "Other" or
  facet (plain-ui only has 4 validated categorical slots for hand-built work).
- One axis — never dual y-scales.
- Color follows the entity, never its rank.
- Sequential = one hue, light->dark. Diverging = two hues + neutral gray.
- Run `dataviz/scripts/validate_palette.js` before shipping any hand-picked
  categorical palette.
- Thin marks; legend for >= 2 series; recessive grid/axes.
- Text wears text tokens, never the series color.
- Status colors are reserved: `good=success`, `warning=warning`,
  `serious=chart-3 (reused)`, `critical=danger`. `serious` shares its hue
  with categorical slot 3 in dark mode — always pair it with an icon+label,
  never color alone.
- Plot the data you have.

## plain-ui-specific notes (hand-built SVG path)

- plain-ui has no built-in sequential/diverging ramp. `references/palette.md`
  has one generated in OKLCH from `--chart-2` (blue) and `--danger-solid`
  (red), validated with `--ordinal` — build another hue's ramp the same way
  (match the OKLCH L/C curve, scale chroma to the base color's peak) if you
  need one.
- All-pairs comparisons (scatter, bubble, map) fail with 4 categorical slots —
  drop to 3 (`--chart-2, --chart-3, --chart-5`: blue/orange/green) and pair
  with direct labels or shape, since CVD sits in the WARN/FAIL band there.
- Light/dark follows plain-ui's `data-theme` attribute as-is (see the CSS
  example in `references/palette.md`).

## Reference files

| File | What it answers |
|------|-----------------|
| `references/components.md` | What plain-ui chart/stat/card components exist, and which this renderer supports |
| `references/palette.md` | The reference palette, validated against plain-ui's tokens (hand-built path) |
| `scripts/render.mjs` | The component renderer — self-contained, no npm install needed |
| `renderer/` | Source for `scripts/render.mjs` / `assets/*` — see "Extending the renderer" |
