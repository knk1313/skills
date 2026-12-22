// Markdown原稿の代わりに「blocks」のJSONを渡すと、plain-uiの実コンポーネントで
// 組んだReact要素を返す。server-entry.mjs(SSR)とclient-entry.mjs(hydration)の
// 両方から読む、共通のツリー定義。
//
// 対応ブロック: references/components.md の一覧を参照。
// 新しいコンポーネントを足す場合は、下の switch に case を足してから、
// このファイルを import するスクリプト（renderer/build.mjs）でバンドルし直す。
import React from "react";
import {
  Card,
  BarChart,
  StatCard,
  LineChart,
  AreaChart,
  ScatterChart,
  RadarChart,
  FunnelChart,
  ComboChart,
  SankeyChart,
  RadialChart,
  HeatmapChart,
  ContributionChart,
  BarList,
  Meter,
  StackedBar,
  Table,
  TableHead,
  TableBody,
  TableRow,
  TableHeaderCell,
  TableCell,
} from "@knk1313/plain-ui/components";

// ChartFrame/ChartLayout（plain-ui内部）自体は枠を描かない(<figure>に
// padding/borderなし)ので、bar-chartと同じくCardで包んで枠と余白を与える。
function cardWrap(key, child) {
  const h = React.createElement;
  return h(Card, { key, className: "p-5" }, child);
}

function buildBlock(block, i) {
  const h = React.createElement;
  switch (block.type) {
    case "stat":
      return h(StatCard, {
        key: i,
        label: block.label,
        value: block.value,
        unit: block.unit,
        change: block.change ?? null,
        changeUnit: block.changeUnit,
        comparison: block.comparison,
        trend: block.trend,
        className: block.className ?? "max-w-xs",
      });

    case "bar-chart":
      return cardWrap(
        i,
        h(BarChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          series: block.series,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          height: block.height ?? 280,
        })
      );

    case "line-chart":
      return cardWrap(
        i,
        h(LineChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          series: block.series,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          height: block.height ?? 280,
          includeZero: block.includeZero,
        })
      );

    case "area-chart":
      return cardWrap(
        i,
        h(AreaChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          series: block.series,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          height: block.height ?? 280,
          stacked: block.stacked,
        })
      );

    case "scatter-chart":
      return cardWrap(
        i,
        h(ScatterChart, {
          label: block.label,
          description: block.description,
          series: block.series,
          xLabel: block.xLabel,
          xUnit: block.xUnit,
          yLabel: block.yLabel,
          yUnit: block.yUnit,
          categoryLabel: block.categoryLabel,
          emptyMessage: block.emptyMessage,
          height: block.height ?? 280,
        })
      );

    case "radar-chart":
      return cardWrap(
        i,
        h(RadarChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          series: block.series,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          height: block.height ?? 280,
        })
      );

    case "funnel-chart":
      return cardWrap(
        i,
        h(FunnelChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          values: block.values,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          emptyMessage: block.emptyMessage,
          height: block.height ?? 280,
        })
      );

    case "combo-chart":
      return cardWrap(
        i,
        h(ComboChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          bars: block.bars,
          lines: block.lines,
          unit: block.unit,
          lineUnit: block.lineUnit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          emptyMessage: block.emptyMessage,
          height: block.height ?? 280,
        })
      );

    case "sankey-chart":
      return cardWrap(
        i,
        h(SankeyChart, {
          label: block.label,
          description: block.description,
          links: block.links,
          unit: block.unit,
          valueLabel: block.valueLabel,
          sourceLabel: block.sourceLabel,
          targetLabel: block.targetLabel,
          emptyMessage: block.emptyMessage,
          height: block.height ?? 280,
        })
      );

    case "radial-chart":
      return cardWrap(
        i,
        h(RadialChart, {
          label: block.label,
          description: block.description,
          items: block.items,
          shape: block.shape,
          unit: block.unit,
          valueLabel: block.valueLabel,
          maxLabel: block.maxLabel,
          categoryLabel: block.categoryLabel,
          emptyMessage: block.emptyMessage,
          height: block.height ?? 280,
        })
      );

    case "heatmap-chart":
      return cardWrap(
        i,
        h(HeatmapChart, {
          label: block.label,
          description: block.description,
          labels: block.labels,
          series: block.series,
          unit: block.unit,
          valueLabel: block.valueLabel,
          seriesLabel: block.seriesLabel,
          emptyMessage: block.emptyMessage,
          height: block.height ?? 280,
        })
      );

    case "contribution-chart":
      return cardWrap(
        i,
        h(ContributionChart, {
          label: block.label,
          description: block.description,
          start: new Date(block.start),
          values: block.values,
          unit: block.unit,
          valueLabel: block.valueLabel,
          weekStartsOn: block.weekStartsOn,
          emptyMessage: block.emptyMessage,
        })
      );

    case "bar-list":
      return cardWrap(
        i,
        h(BarList, {
          label: block.label,
          description: block.description,
          items: block.items,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          emptyMessage: block.emptyMessage,
        })
      );

    case "stacked-bar":
      return cardWrap(
        i,
        h(StackedBar, {
          label: block.label,
          description: block.description,
          items: block.items,
          unit: block.unit,
          valueLabel: block.valueLabel,
          categoryLabel: block.categoryLabel,
          emptyMessage: block.emptyMessage,
        })
      );

    case "meter":
      // MeterはHTML <meter> のラッパーで、ChartFrameを使わない(label/description
      // を持たない)。見出しが要るときはblock.labelをCardの上に自前で置く。
      return h(
        Card,
        { key: i, className: "p-5 space-y-2" },
        block.label && h("p", { className: "font-medium" }, block.label),
        h(Meter, {
          value: block.value,
          min: block.min,
          max: block.max,
          low: block.low,
          high: block.high,
          optimum: block.optimum,
          valueText: block.valueText,
          levelLabels: block.levelLabels,
        })
      );

    case "table": {
      // plain-uiの DataTable は検索・並べ替え・ページ送りなど実行時の状態
      // (onNavigate/rowKey/searchParams等の関数props)が前提で、静的な
      // JSONからは組み立てられない。ここでは素のTable系プリミティブ
      // (Table/TableHead/TableBody/TableRow/TableHeaderCell/TableCell)
      // で「columns + rows」を描く、シンプルな表だけをサポートする。
      const columns = block.columns ?? [];
      const rows = block.rows ?? [];
      const align = block.align ?? [];
      const cellClass = (idx) => (align[idx] === "right" ? "text-right" : undefined);
      return h(
        Card,
        { key: i, className: "p-5 space-y-2 overflow-x-auto" },
        block.label && h("p", { className: "font-medium" }, block.label),
        block.description &&
          h("p", { className: "text-sm text-muted-foreground" }, block.description),
        h(
          Table,
          {},
          h(
            TableHead,
            {},
            h(
              TableRow,
              {},
              ...columns.map((c, ci) =>
                h(TableHeaderCell, { key: ci, className: cellClass(ci) }, c)
              )
            )
          ),
          h(
            TableBody,
            {},
            ...rows.map((row, ri) =>
              h(
                TableRow,
                { key: ri },
                ...row.map((cell, ci) => h(TableCell, { key: ci, className: cellClass(ci) }, cell))
              )
            )
          )
        )
      );
    }

    default:
      throw new Error(`unknown block type: ${block.type}`);
  }
}

export function buildTree(data) {
  const h = React.createElement;
  return h(
    "div",
    { className: "min-h-screen bg-background text-foreground p-8" },
    h(
      "div",
      { className: "mx-auto max-w-3xl space-y-6" },
      h("h1", { className: "text-lg font-semibold" }, data.title),
      data.note && h("p", { className: "text-sm text-muted-foreground" }, data.note),
      ...(data.blocks ?? []).map(buildBlock)
    )
  );
}
