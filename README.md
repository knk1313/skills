# skills

自作のClaude Codeのスキルの一覧です。パッケージを入れて動くスクリプトや独自のCIを持つスキルは、それぞれのリポジトリに本体があります。SKILL.mdと、標準ライブラリだけで動く小さなスクリプトで済むスキルは、このリポジトリの`plugins/`に本体を置きます。カタログを一度登録すれば、その中から欲しいスキルだけを選んで入れられます。

## 動作環境

- Claude Code（プラグインとマーケットプレイスの機能を使う）
- 各スキルが求めるもの（それぞれのリポジトリのREADMEを参照）

## 使い方

カタログを登録します。

```text
/plugin marketplace add knk1313/skills
```

使いたいスキルを選んで入れます。`/plugin`の画面から選ぶこともできます。

```text
/plugin install paper-analysis@knk1313-skills
/plugin install quick-research@knk1313-skills
/plugin install docs-rules@knk1313-skills
/plugin install repo-kit@knk1313-skills
/plugin install presentation-slides@knk1313-skills
/plugin install svg-figure-rules@knk1313-skills
```

カタログに載ったスキルの更新を取り込むときは、次を実行します。

```text
/plugin marketplace update knk1313-skills
```

各スキルのリポジトリにも、そのスキルだけを入れるためのマーケットプレイスがあります。同じスキルを両方から入れると二重になるため、どちらか一方から入れます。

Claudeアプリ（claude.ai、デスクトップ）では、スキルのzipを設定のスキルの画面からアップロードします。zipは、別のリポジトリのスキルはそのリポジトリのReleasesに、`plugins/`のスキルはこのリポジトリのReleasesにあります。

## スキルの一覧

### 調査系

| スキル | 内容 |
| --- | --- |
| [paper-analysis](https://github.com/knk1313/paper-analysis) | 論文1本を、本文に書かれた事実だけを根拠に読み解き、日本語のレポート（HTML）にまとめる。PDF、arXivのURLやID、DOIを渡して使う |
| [quick-research](https://github.com/knk1313/quick-research) | 「〇〇ってなんだっけ」のような軽い知識の質問に、事実で書いた一言、要点、例、出典の形で答える。数字・年・固有名詞は出典の本文と照合してから返す |
| [research-report](https://github.com/knk1313/research-report) | テーマや問いについて調べ、出典つきの日本語のレポート（HTML）にまとめる |

### 日常系

| スキル | 内容 |
| --- | --- |
| [docs-rules](https://github.com/knk1313/docs-rules) | 日本語の文書を、共通の表記・文体ルールと文書種別ごとの構成に沿って書く。セッションログ、提案書、論文、手順書、画面の文言などに使う |
| [presentation-slides](https://github.com/knk1313/presentation-slides) | 発表スライドを、聴衆とコアメッセージから設計し、1枚1メッセージのアウトラインを確かめてから作る。学会、卒論・修論、ゼミ、LT、提案資料に使う |
| [svg-figure-rules](plugins/svg-figure-rules) | SVGのコードで図を作る・直すときに、白黒、幅1200、文字3段階、余白・線の太さ・クラス名を固定し、複数の図の見た目をそろえる |

### 開発系

| スキル | 内容 |
| --- | --- |
| [repo-kit](https://github.com/knk1313/repo-kit) | リポジトリの土台を足す`setup`、公開前に整える`publish`、開発中の品質と安全性を読み取りだけで診断する`health-check`と観点ごとのレビュー（セキュリティ、バグ、設計、テスト、性能、UX、依存、ドキュメント、負債、アクセシビリティ、運用）、不足しているテストを書き足す`test-add` |

## スキルを足すとき

置き場所は、スキルの中身で決めます。

| スキルの中身 | 置き場所 |
| --- | --- |
| SKILL.mdと、標準ライブラリだけで動く小さなスクリプト（入れるパッケージがない） | このリポジトリの`plugins/<スキル名>/` |
| 入れるパッケージがあるスクリプト、独自のCIがある。または更新が多い | スキルごとのリポジトリ |

### このリポジトリに置く場合

1. `plugins/<スキル名>/skills/<スキル名>/SKILL.md`を置く
2. `plugins/<スキル名>/.claude-plugin/plugin.json`を置き、`version`を書く
3. `.claude-plugin/marketplace.json`の`plugins`に、`"source": "./plugins/<スキル名>"`の1件を足す
4. このREADMEの、当てはまる区分の表に1行足す

### 別のリポジトリに置く場合

1. スキルのリポジトリのルートに`.claude-plugin/plugin.json`を置く
2. このリポジトリの`.claude-plugin/marketplace.json`の`plugins`に、そのリポジトリを指す1件を足す
3. このREADMEの、当てはまる区分の表に1行足す

## 版の管理

- 別のリポジトリのスキルは、そのリポジトリの`plugin.json`の`version`とタグで管理します
- `plugins/`のスキルは、それぞれの`plugin.json`の`version`で管理します。版を上げたら、このリポジトリで`v<年月日>`の形のタグを付けてReleaseを公開します。`release-zip.yml`が、`plugins/`のスキルのzipをReleaseに添付します
