---
name: "svg-figure-rules"
description: "SVGのコードで図（フロー図、構成図、比較図、概念図など）を作る・直すときに使う。白黒、幅1200、文字3段階、余白・線の太さ・クラス名を固定し、複数の図の見た目をそろえる。"
---

# SVG図のルール

SVGのコードで図を作るときのルール。複数の図の見た目をそろえることを最優先にする。論文、レポート、スライド、ドキュメントなど、載せ先は問わない。

## 進め方

1. 同じ文書にすでに図がある場合は先に読む。クラス名、値、レイアウトがこのルールと違っていたら、既存の図に合わせるかをユーザーに確認する。
2. 載せる幅（掲載幅）を決める。指定がなければ15cmとする。
3. 「8. 雛形」から書き始め、1〜7のルールに沿って中身を描く。
4. 「9. 仕上げの確認」をすべて行ってから渡す。

データのグラフ（棒グラフ、折れ線グラフなど）にも1〜3の文字と色のルールは使えるが、軸や目盛りの組み方はこのスキルの対象外とする。

## 1. キャンバス

- `viewBox`の幅は**1200**で固定する。高さは内容に合わせて決める。
- `width`と`height`には`viewBox`と同じ値を書く。
- 縮めたあとの文字の大きさは次の表で見る。

  | 掲載幅 | 26px（本文） | 32px（見出し） |
  |---|---|---|
  | 15cm | 9.2pt | 11.3pt |
  | 13cm | 8.0pt | 9.8pt |
  | 10cm | 6.1pt | 7.6pt |

- 掲載幅が13cm未満になると本文が8ptを下回る。その場合は文字を小さくせず、図の中身を減らすかキャンバスを分ける。
- 最初の要素として、図全体と同じ大きさの白い`rect`（`.background`）を置く。透過のまま貼ると、背景が白くない環境で崩れるため。

## 2. 色

- **白と黒だけ**で描く。塗りは`#ffffff`、線と文字は`#000000`を使う。
- 種類の区別は色に頼らず、**実線か破線か、太いか細いか**でつける。白黒で印刷しても読めるようにするため。
- 背景に回したい要素（たくさんのエッジ、目盛りの補助線など）だけは、灰色（`#9a9a9a`）の細い線（1.5）にして目立たせないようにしてよい。灰色はこの1色だけにする。

## 3. 文字

- フォントの指定は全図で共通にする。

  ```css
  text {
    font-family: "Noto Sans JP", "Hiragino Sans", "Yu Gothic", sans-serif;
  }
  ```

- 使う大きさは次の3段階だけにする。

  | クラス | 大きさ | 太さ | 用途 |
  |---|---|---|---|
  | `.title` | 32px | 700 | パネルの見出し |
  | `.label` | 26px | 通常 | 本文、ノード名、凡例、数値 |
  | `.label-strong` | 26px | 700 | 本文の中の小見出し、強調したい語や記号 |

- 本文の文字を26pxより小さくしない。
- 複数行は`<text>`の中に`<tspan>`を並べて組む。1行目は`dy="0"`、2行目からは`dy="36"`にし、各`<tspan>`に同じ`x`を書く。行送りは**36px**（26pxの約1.4倍）にそろえる。
- 和文と英数字の間には半角スペースを1つ入れる（例：「API から」「LLM による」）。
- 1行の文字数は、枠の内側の幅に収まるように手で改行する。26pxの和文は1文字26px、半角英数字は1文字およそ15pxで見積もる。SVGは自動で折り返さないため、書いたあとに表示して、はみ出していないか確かめる。

## 4. 余白とレイアウト

数値は幅1200pxのときのもの。

| 箇所 | 値 |
|---|---|
| 図の外側の余白 | 左右12px、上下24px |
| パネルの間（間に矢印がないとき） | 16px |
| パネルの間（間に流れの矢印を置くとき） | 32px（矢印は24px） |
| パネルの見出しのベースライン | パネル上端から44px下。中央揃え（`text-anchor="middle"`） |
| パネルの中身の開始位置 | パネル上端から64px下 |
| パネルの内側に置く枠 | パネルの端から12px内側 |
| 枠の中の文字 | 枠の左端から16px内側 |
| 縦に並べる枠どうしの間 | 12px |
| 凡例の段の間 | 40px |

- 横に並べるパネルは**幅をそろえる**。幅は`(1200 − 24 − 間隔 × (枚数 − 1)) / 枚数`で出し、端数は切り捨てて、あまりを右の余白に足す。

  | 枚数 | 間隔16px（矢印なし） | 間隔32px（矢印あり） |
  |---|---|---|
  | 2枚 | 580px | 572px |
  | 3枚 | 381px | 370px |
  | 4枚 | 282px | 270px |

- 左から右、上から下へ読む流れにする（入力 → 処理 → 出力、図 → 説明 など）。
- パネルを使わない図（1つのフロー図など）でも、外側の余白と枠・文字の内側の余白は同じ値にする。

## 5. 線の太さと角丸

線の太さは「細い 1.5」「普通 2」「太い 3」の3段階だけにする。0.2〜0.4の差は縮めると見分けられないため、段階を増やさない。

| 要素 | クラス | 線の太さ | 角丸（`rx`） |
|---|---|---|---|
| パネル | `.panel` | 1.5 | 10 |
| パネルの中の枠・カード | `.card` | 2 | 5 |
| 吹き出し | `.callout` | 2 | ― |
| ノードの円 | `.node` | 2 | ― |
| 強調したい大きな枠（中心となる仕組みなど） | `.emphasis` | 3 | 14 |
| 主な流れ・確かな関係を表す矢印（実線） | `.flow` | 3 | ― |
| 補足的・不確か・推定の関係を表す矢印（破線） | `.flow-dashed` | 3、`stroke-dasharray: 10 8` | ― |
| 補助線（基準線、区切りなど） | `.guide` | 1.5、`stroke-dasharray: 4 4` | ― |
| 背景に回す線 | `.muted` | 1.5（`#9a9a9a`） | ― |

- 破線も実線と同じ太さにする。
- 実線と破線の意味は図ごとに凡例で示す。同じ文書の中では、同じ線種に同じ意味を持たせる。
- 吹き出しは`path`で描き、しっぽは左下に下向きにつける。

## 6. コードの書き方

- ルート要素には`role="img"`と`aria-labelledby`をつけ、`<title>`（図の名前）と`<desc>`（図が何を示すかの説明）を書く。
- 見た目はすべて`<style>`の**クラス**で指定する。個々の要素に`fill`や`stroke`を直接書かない。
- クラス名は「5. 線の太さと角丸」の表と「3. 文字」の表にあるものを使う。新しい種類の要素が必要なときだけクラスを足し、足したクラスは同じ文書の全図で同じ名前と値にする。
- 意味のまとまりごとに`<g id="...">`で囲む。idは英語のケバブケース（`panel-input`、`edge-a-b`、`legend`など）にする。
- 各グループの直前に、何を描いているかを**日本語のコメント**で書く。
- まとまりごと位置をずらすときは、中の座標を書き換えず、`<g>`に`transform="translate(x y)"`をつける。ずらした理由もコメントに書く。

## 7. 凡例

- 線種や枠の種類を2つ以上使う図には凡例を置く。
- 凡例は図の下か右下にまとめ、線の見本（長さ60px）と`.label`の説明を横に並べる。

## 8. 雛形

2枚のパネルを横に並べる例。

```xml
<svg xmlns="http://www.w3.org/2000/svg"
     viewBox="0 0 1200 600"
     width="1200" height="600"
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

## 9. 仕上げの確認

- ブラウザで開き、文字が枠からはみ出していないか、矢じりがノードや枠に重なっていないかを見る。
- 掲載幅に縮めて表示し、本文の文字が読めるかを確かめる。
- 白黒で見ても、凡例の線の種類が区別できるかを確かめる。
- 同じ文書の既存の図と並べて、見出しの位置、パネルの余白、線の太さ、クラス名がそろっているかを確かめる。