# plain-ui's own chart/stat/card components

`@knk1313/plain-ui` ships real React components for most chart forms —
rendering through them (via `scripts/render.mjs`) is the default path (see
`SKILL.md`). This file maps the form you need to the plain-ui component that
draws it, and says which of them this skill's renderer currently wires up.

| Form | plain-ui component | Use it for | Block type (renderer) |
|---|---|---|---|
| Single headline number | `StatCard` | A hero figure with optional delta + sparkline | `stat` ✅ |
| Compare categories / time | `BarChart` | Grouped vertical bars, items along one axis | `bar-chart` ✅ |
| Trend over time | `LineChart` | Multi-series line, recency / direction | `line-chart` ✅ |
| Trend + magnitude, or stacked total | `AreaChart` | Filled area under a line; stacked = part-to-whole over time | `area-chart` ✅ |
| Two numeric variables | `ScatterChart` | Relationship / outliers between two measures | `scatter-chart` ✅ |
| 3+ same-scale dimensions | `RadarChart` | Shape comparison across axes (e.g. this period vs last) | `radar-chart` ✅ |
| Sequential drop-off | `FunnelChart` | Stage-by-stage counts and conversion rate | `funnel-chart` ✅ |
| Bar + overlaid line, two measures | `ComboChart` | e.g. volume (bar) and its resolution rate (line) | `combo-chart` ✅ |
| Flow / split of one quantity | `SankeyChart` | Where a quantity comes from and splits to | `sankey-chart` ✅ |
| Progress toward a target | `RadialChart` | Arc gauge, optional `shape="half"` | `radial-chart` ✅ |
| Value by two categorical axes | `HeatmapChart` | Cell shading by day×hour, etc. | `heatmap-chart` ✅ |
| Daily activity over a year | `ContributionChart` | Calendar-grid heatmap (commit-graph style) | `contribution-chart` ✅ |
| Ranked list of quantities | `BarList` | A sorted list of bars, no axis | `bar-list` ✅ |
| One whole split into parts | `StackedBar` | A single bar's breakdown (not a time series) | `stacked-bar` ✅ |
| Single value vs. a target range | `Meter` | A filled track, severity-colored | `meter` ✅ |
| Supporting table (static) | `Table` (+`TableHead`/`TableBody`/`TableRow`/`TableHeaderCell`/`TableCell`) | A plain `columns` + `rows` table, outside any chart's own table-view toggle | `table` ✅ |
| Supporting table (interactive) | `DataTable` | Search/sort/filter/paginate over live app state | **not wired — architecturally out of scope**, see note below |
| Generic surface | `Card` | Wraps a chart (used automatically for every chart/meter/table block) | n/a — used internally |

All chart forms above are wired. `dataviz/references/anti-patterns.md`'s hand-built
path remains for a form `dataviz` defines that plain-ui has no component for
at all (emphasis/highlight bars, a diverging bar, dumbbell/range plots —
tracked as upstream `knk1313/plain-ui` issues #195, #196, #197, since plain-ui
itself has no component for them yet either) — see "Only when none of the
above fits" below.

### Why `DataTable` isn't wired, and won't be the same way

`DataTable`'s props (`searchParams`, `onNavigate`, `rowKey`, `onRetry`,
`bulkActions`, …) are callback functions and live URL/request state — there's
no way to express those in a static `blocks` JSON rendered once to a string.
It's built for a real app page, not a one-shot report. If you need a plain
table in a rendered page, use the `table` block type (wired above), which
goes through the same-package `Table` primitives instead — styled consistently
with plain-ui, just without `DataTable`'s search/sort/pagination.

## Where the authoritative prop docs live

Each component's own doc (installed at
`node_modules/@knk1313/plain-ui/docs/components/<name>.md` wherever plain-ui
is installed, e.g. inside `renderer/` when extending) spells out required
props, writing rules (unit formatting, series/item limits, empty-state text)
and when-to-use guidance in Japanese — read it before adding a `case`, and pass
its props straight through from the block JSON. `docs/chart.md` is the shared
index for drawing/color/axis/legend/tooltip rules that apply across all of
them.

## Only when none of the above fits

A bespoke figure dataviz itself defines but plain-ui doesn't ship as a
component — a custom hero layout, a meter with a non-standard track — still
gets hand-built in plain HTML/SVG, following `dataviz/references/marks-and-anatomy.md`
for the mark spec and `dataviz/references/color-formula.md` / `references/palette.md`
for color, validated with `dataviz/scripts/validate_palette.js`. That's the exception
path, not the default.
