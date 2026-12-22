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
/plugin install research-report@knk1313-skills
/plugin install info-gathering@knk1313-skills
/plugin install docs-rules@knk1313-skills
/plugin install presentation-slides@knk1313-skills
/plugin install svg-figure-rules@knk1313-skills
/plugin install task-breakdown@knk1313-skills
/plugin install business-email-writing@knk1313-skills
/plugin install procedure-guide@knk1313-skills
/plugin install restaurant-finder@knk1313-skills
/plugin install understanding-check@knk1313-skills
/plugin install usage-before-reset@knk1313-skills
/plugin install slack-message-writing@knk1313-skills
/plugin install plain-ui-dataviz@knk1313-skills
/plugin install harness@knk1313-skills
/plugin install create-skills@knk1313-skills
```

カタログに載ったスキルの更新を取り込むときは、次を実行します。

```text
/plugin marketplace update knk1313-skills
```

Claude Codeで入るのは、各スキルのリポジトリの`main`の最新です。どのスキルを更新しても、このカタログを更新すれば取り込めます。手で更新しないときは、`/plugin`の画面でこのマーケットプレイスの自動更新を有効にします。

各スキルのリポジトリにも、そのスキルだけを入れるためのマーケットプレイスがあります。同じスキルを両方から入れると二重になるため、どちらか一方から入れます。

Claudeアプリ（claude.ai、デスクトップ）では、スキルのzipを設定のスキルの画面からアップロードします。全スキルの最新のzipは、このリポジトリのReleaseの[「全スキルの最新のzip」](https://github.com/knk1313/skills/releases/tag/all-skills)にまとめてあります。別のリポジトリのスキルも含め、どれかの版が上がると1時間以内に入れ替わります。`harness`のzipは、まだありません。

## スキルの一覧

### 調査系

| スキル | 内容 |
| --- | --- |
| [paper-analysis](https://github.com/knk1313/paper-analysis) | 論文1本を、本文に書かれた事実だけを根拠に読み解き、日本語のレポート（HTML）にまとめる。PDF、arXivのURLやID、DOIを渡して使う |
| [quick-research](https://github.com/knk1313/quick-research) | 「〇〇ってなんだっけ」のような軽い知識の質問に、事実で書いた一言、要点、例、出典の形で答える。数字・年・固有名詞は出典の本文と照合してから返す |
| [research-report](https://github.com/knk1313/research-report) | テーマや問いについて調べ、出典つきの日本語のレポート（HTML）にまとめる |
| [info-gathering](plugins/info-gathering) | 業界や分野の知識を日々の習慣として集め続ける。調べる目的を「浴びる・磨く・口説く」で決め、読む先をキーワード・メディア・キュレーターの3軸で組み、読んだ情報を次の問いに変える |

### 日常系

| スキル | 内容 |
| --- | --- |
| [docs-rules](https://github.com/knk1313/docs-rules) | 日本語の文書を、共通の表記・文体ルールと文書種別ごとの構成に沿って書く。セッションログ、提案書、論文、手順書、画面の文言などに使う |
| [presentation-slides](https://github.com/knk1313/presentation-slides) | 発表スライドを、聴衆とコアメッセージから設計し、1枚1メッセージのアウトラインを確かめてから作る。学会、卒論・修論、ゼミ、LT、提案資料に使う |
| [svg-figure-rules](plugins/svg-figure-rules) | SVGのコードで図を作る・直すときに、白黒、幅1200、文字3段階、余白・線の太さ・クラス名を固定し、複数の図の見た目をそろえる |
| [task-breakdown](plugins/task-breakdown) | 「タスク入れて」のようなざっくりした依頼を、ゴールの仮説と完了の形から逆算して、すぐ着手できる具体的なタスクに分解する |
| [business-email-writing](plugins/business-email-writing) | 仕事で送る日本語のメール（社外の取引先あて、社内あて）の下書きを、本人の構成と言い回しで作る。宛名、書き出し、依頼、日程調整、お詫び、結びなどの型を場面ごとに選んで組み立てる |
| [procedure-guide](plugins/procedure-guide) | 役所・会社・保険・年金・税などの手続きのやり方を、公式の情報で確かめて返す。必要書類、期限、受付時間、次に来る手続きまでをまとめる |
| [restaurant-finder](plugins/restaurant-finder) | 今から行ける飲食店を、好み・予算・営業時間で絞り、少ない往復で1店に決める。好みは記憶にあれば使い、なければその場で聞く |
| [understanding-check](plugins/understanding-check) | 自分の言葉で書いた概念や仕組みの説明を読み、合っているところとずれているところを、小さな具体例と確認問題つきで返す |
| [usage-before-reset](plugins/usage-before-reset) | Claudeの週間上限のリセット前に、残った使用量で開いているIssueや溜まった案を片付ける。PRを作るところで止め、マージはしない |
| [slack-message-writing](plugins/slack-message-writing) | 仕事のSlackで送るメッセージの下書きを、本人の書き方で作る。PRの確認依頼、日程調整、案内、進捗の確認などの型を使う |
| [plain-ui-dataviz](plugins/plain-ui-dataviz) | [plain-ui](https://github.com/knk1313/plain-ui)のチャート部品を使って、グラフやダッシュボードのHTMLを作る。Node.jsが要る。plain-uiにない図は、Claude Codeに同梱の`dataviz`スキルの手順で作る |

### 開発系

| スキル | 内容 |
| --- | --- |
| [harness](https://github.com/knk1313/harness) | Claude Codeで開発するためのコマンドとスキルの集まり。設計と実装を分ける[design-handoff](https://github.com/knk1313/harness/tree/main/skills/design-handoff)、PRを作る[create-pr](https://github.com/knk1313/harness/tree/main/skills/create-pr)、差分をレビューするdiff-reviewが入る |
| [create-skills](plugins/create-skills) | スキルを作る・直す・載せるときの入口として、置き場所、版の付け方、配布までを同じ形にそろえる |

## スキルを足すとき

置き場所は、スキルの中身で決めます。

| スキルの中身 | 置き場所 |
| --- | --- |
| SKILL.mdと、標準ライブラリだけで動く小さなスクリプト、ビルド済みのスクリプト（使うときに入れるパッケージがない） | このリポジトリの`plugins/<スキル名>/` |
| 入れるパッケージがあるスクリプト、独自のCIがある。または更新が多い | スキルごとのリポジトリ |
| 開発に使うスキル | [harness](https://github.com/knk1313/harness)の`skills/`。カタログには`harness`の1件だけを載せる |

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

- 別のリポジトリのスキルは、そのリポジトリのタグとReleaseで管理します
- `plugins/`のスキルは、それぞれの`plugin.json`の`version`で管理します。版を上げたら、このリポジトリで`vX.Y.Z`の形のタグを付けてReleaseを公開します。`release-zip.yml`が、`plugins/`のスキルのzipをReleaseに添付します
- このリポジトリのタグも、ほかのスキルのリポジトリと同じく[Semantic Versioning 2.0.0](https://semver.org/lang/ja/)に従います。スキルを足したときや、`plugins/`のスキルの版のマイナーかメジャーを上げたときはマイナー、`plugins/`のスキルの直しだけのときはパッチ、スキルを外したり名前を変えたりしたときはメジャーを上げます。最初の版は`v0.1.0`です。日付の形のタグ（`v20261202`など）は使いません。`release-zip.yml`は、`vX.Y.Z`の形でないタグでは止まります
- `bundle.yml`が1時間ごとに各スキルの最新のReleaseを確かめ、版が変わっていればRelease「all-skills」のzipを入れ替えます。スキルのリポジトリはすべて公開なので、トークンは要りません。非公開のリポジトリを載せるときだけ、リポジトリのシークレット`SKILLS_READ_TOKEN`に読み取り用のトークンを入れます
