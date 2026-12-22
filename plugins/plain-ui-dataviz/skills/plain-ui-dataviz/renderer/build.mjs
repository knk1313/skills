// plain-ui-dataviz スキルに配置する3つの成果物をビルドする。
//   assets/plain-ui.css   - BarChart/StatCard/Card が使うクラスだけのTailwind CSS
//   assets/client-bundle.js - ブラウザで実行する React+plain-ui のバンドル(hydration用)
//   scripts/render.mjs   - Node で実行する自己完結SSRスクリプト(node_modules不要)
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import path from "node:path";
import * as esbuild from "esbuild";

const ROOT = process.cwd();
const OUT_SCRIPTS = path.join(ROOT, "out", "scripts");
const OUT_ASSETS = path.join(ROOT, "out", "assets");
mkdirSync(OUT_SCRIPTS, { recursive: true });
mkdirSync(OUT_ASSETS, { recursive: true });

// 1. クライアントバンドル(ブラウザ向け, hydration用)
const clientBundle = await esbuild.build({
  entryPoints: [path.join(ROOT, "client-entry.mjs")],
  bundle: true,
  format: "iife",
  platform: "browser",
  write: false,
  jsx: "automatic",
  minify: true,
  define: { "process.env.NODE_ENV": '"production"' },
});
writeFileSync(path.join(OUT_ASSETS, "client-bundle.js"), clientBundle.outputFiles[0].text, "utf8");

// 2. Tailwind CSS: サンプルデータでSSRしたHTMLをスキャンして、使われているクラスだけ出す
//    (配線済みの全コンポーネントが使うクラス一式。sample-input.jsonは全ブロック型を
//    1つずつ含むので、新しいコンポーネントを足したら、まずここにそのブロックを足してから
//    再ビルドする——そうしないとCSSに必要なクラスが入らない)
const { buildTree } = await import("./build-tree.mjs");
const { renderToStaticMarkup } = await import("react-dom/server");
const sampleData = JSON.parse(readFileSync(path.join(ROOT, "sample-input.json"), "utf8"));
const sampleHtml = renderToStaticMarkup(buildTree(sampleData));
const scanFile = path.join(ROOT, ".scan-build.html");
writeFileSync(scanFile, sampleHtml, "utf8");
const inputCss = path.join(ROOT, ".scan-build.css");
writeFileSync(
  inputCss,
  `@import "tailwindcss";\n@import "@knk1313/plain-ui/tokens.css";\n@source "${scanFile}";\n`,
  "utf8"
);
const outputCssPath = path.join(OUT_ASSETS, "plain-ui.css");
execFileSync(path.join(ROOT, "node_modules/.bin/tailwindcss"), ["-i", inputCss, "-o", outputCssPath], {
  stdio: "inherit",
});

// 3. サーバーバンドル(Node向け, render.mjs本体)
await esbuild.build({
  entryPoints: [path.join(ROOT, "server-entry.mjs")],
  bundle: true,
  format: "esm",
  platform: "node",
  outfile: path.join(OUT_SCRIPTS, "render.mjs"),
  minify: true,
  banner: {
    js: "import { createRequire as __createRequire } from 'node:module'; const require = __createRequire(import.meta.url);",
  },
  define: { "process.env.NODE_ENV": '"production"' },
});

console.log("build done ->", OUT_SCRIPTS, OUT_ASSETS);
