// このファイルはソース。esbuildでNode向けにバンドルして
// plain-ui-dataviz/scripts/render.mjs として配置する(研究レポートskillのrender.mjsと同じ方式)。
// バンドル後は node_modules なしで動く — ただし assets/plain-ui.css と
// assets/client-bundle.js はバンドルに含めず、実行時に隣のファイルとして読む
// (チャートの見た目を直接編集・差し替えできるようにするため)。
//
// 使い方: node render.mjs <input.json> <output.html>
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { renderToStaticMarkup } from "react-dom/server";
import { buildTree } from "./build-tree.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ASSETS_DIR = path.join(__dirname, "..", "assets");

const [, , inputPath, outputPath] = process.argv;
if (!inputPath || !outputPath) {
  console.error("usage: node render.mjs <input.json> <output.html>");
  process.exit(1);
}

const data = JSON.parse(readFileSync(inputPath, "utf8"));
const bodyHtml = renderToStaticMarkup(buildTree(data));

const css = readFileSync(path.join(ASSETS_DIR, "plain-ui.css"), "utf8");
const clientJs = readFileSync(path.join(ASSETS_DIR, "client-bundle.js"), "utf8");

const page = `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>${data.title}</title>
<style>${css}</style>
</head>
<body>
<div id="app">${bodyHtml}</div>
<script>window.__CHART_DATA__ = ${JSON.stringify(data)};</script>
<script>${clientJs}</script>
</body>
</html>
`;

writeFileSync(outputPath, page, "utf8");
console.log("wrote", outputPath, `(${(page.length / 1024).toFixed(1)} KB)`);
