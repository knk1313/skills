# AGENTS.md

このファイルは、このリポジトリで動くAIコーディングエージェント（Claude Code、OpenAI Codexなど）が共通で参照する**禁止事項と最低限のチェック**を集めた索引である。

- **Claude Code**：ルートの`CLAUDE.md`が`@AGENTS.md`で取り込む
- **OpenAI Codex**：ルートの`AGENTS.md`を直接読み込む

本ファイルは、AIが**コードを書く・直す・出す**ときに踏み外してはいけない事項に絞る。

## プロジェクト概要

`README.md`を参照。このリポジトリはスキルのカタログである。パッケージを入れて動くスクリプトや独自のCIを持つスキルは別のリポジトリに置き、SKILL.mdと使うときにパッケージを入れなくてよいスクリプトで済むスキルは`plugins/<スキル名>/`に本体を置く。開発に使うスキルは[harness](https://github.com/knk1313/harness)に置く。スキルを載せるときは、`.claude-plugin/marketplace.json`の`plugins`と、READMEの区分（調査系・日常系・開発系）の表の両方に足す。置き場所の決め方はREADMEの「スキルを足すとき」を参照。

## コマンド

リポジトリのルートで実行する。依存パッケージとビルドはない。`plugins/`のスキルのテストは、Pythonの標準ライブラリだけで動く（`python3 -m unittest discover -s plugins/<スキル名>/tests`。`plain-ui-dataviz`だけはNode.jsも使う。`note-thumbnail-maker`の画像のテストは、Pillowがある環境だけで動く）。

| 用途 | コマンド |
| --- | --- |
| カタログの JSON が読めるかの確認 | `jq empty .claude-plugin/marketplace.json` |
| `.github/scripts/`のテスト | `python3 -m unittest discover -s tests` |
| カタログの書式の検証 | `claude plugin validate .` |
| `plugins/`のプラグインの検証 | `claude plugin validate plugins/<スキル名>` |

## git操作

**gitを操作しない**。次の操作は、すべて人間が行う。人間が明示的に依頼したときだけ実行する。

- ブランチの作成・切り替え
- `add`、`commit`、`push`、`merge`、`rebase`、`reset`、`stash`
- PRの作成

コードの変更は、作業ツリーに残すところまでで止める。状態を確認する読み取り専用のコマンド（`git status`、`git log`、`git diff`など）は実行してよい。

## ドキュメント

**ドキュメントと既存のコードが食い違うときは、動いているコードを正とする**。

- コードを変えたら、それを説明するドキュメントも同じ変更の中で直す
- ほかの食い違いは、正しい中身がコードから確かめられ、1つの節に収まるなら、その場で直して返答に書く
- コードのほうが誤りかもしれないもの、方針や仕様を変えるもの、1つの節を超えるものは直さず、最後の返答で挙げる
- 情報を増やしすぎない。コードを読めばわかることは書かず、ほかの文書にあることはリンクにする。書き足す前に、古い記述を消せないか見る
- Markdownの文書は、AGENTS.mdを含め、1ファイル10,000文字以内にする（数え方：UTF-8のロケールで`wc -m`）。新しく超えるなら削るか、ファイルを分けてリンクする。すでに超えているファイルは、触っても文字数を増やさない

## 規約

- **コミットメッセージ**：日本語。1行目に`feat:`などの種別prefixを付ける（`feat`、`fix`、`refactor`、`perf`、`chore`、`docs`、`test`、`ci`）。
- **Issue**：タイトルに種別prefixを付ける。本文は`.github/ISSUE_TEMPLATE/`のテンプレート（`機能追加.md`か`バグ修正.md`）を選び、その見出し構成のまま全項目を埋める。調査タスクは`機能追加.md`を使う。
- **PR**：`.github/pull_request_template.md`の見出し構成のまま全項目を埋める。
- **コードのコメント・ドキュメント文字列**：日本語で書く。
