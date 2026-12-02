# AGENTS.md

このファイルは、このリポジトリで動くAIコーディングエージェント（Claude Code、OpenAI Codexなど）が共通で参照する**禁止事項と最低限のチェック**を集めた索引である。

- **Claude Code**：ルートの`CLAUDE.md`が`@AGENTS.md`で取り込む
- **OpenAI Codex**：ルートの`AGENTS.md`を直接読み込む

本ファイルは、AIが**コードを書く・直す・出す**ときに踏み外してはいけない事項に絞る。

## プロジェクト概要

`README.md`を参照。このリポジトリはスキルのカタログである。パッケージを入れて動くスクリプトや独自のCIを持つスキルは別のリポジトリに置き、SKILL.mdと標準ライブラリだけの小さなスクリプトで済むスキルは`plugins/<スキル名>/`に本体を置く。スキルを載せるときは、`.claude-plugin/marketplace.json`の`plugins`と、READMEの区分（調査系・日常系・開発系）の表の両方に足す。置き場所の決め方はREADMEの「スキルを足すとき」を参照。

## コマンド

リポジトリのルートで実行する。依存パッケージとビルドはない。`plugins/`のスキルのテストは、Pythonの標準ライブラリだけで動く（`python3 -m unittest discover -s plugins/<スキル名>/tests`）。

| 用途 | コマンド |
| --- | --- |
| カタログの JSON が読めるかの確認 | `jq empty .claude-plugin/marketplace.json` |
| カタログの書式の検証 | `claude plugin validate .` |
| `plugins/`のプラグインの検証 | `claude plugin validate plugins/<スキル名>` |

## git操作

**gitを操作しない**。次の操作は、すべて人間が行う。人間が明示的に依頼したときだけ実行する。

- ブランチの作成・切り替え
- `add`、`commit`、`push`、`merge`、`rebase`、`reset`、`stash`
- PRの作成

コードの変更は、作業ツリーに残すところまでで止める。状態を確認する読み取り専用のコマンド（`git status`、`git log`、`git diff`など）は実行してよい。

## ドキュメントとコードの食い違い

**ドキュメントと既存のコードが食い違うときは、コードの書き方に従う**。READMEや注記の説明が古いまま残っていることがあるため、動いているコードを正とする。

見つけた食い違いは、その場で黙って直さず、作業の最後の返答ですべて挙げる。ドキュメントを直すかどうかは、人間が決める。

## 規約

- **コミットメッセージ**：日本語。1行目に`feat:`などの種別prefixを付ける（`feat`、`fix`、`refactor`、`perf`、`chore`、`docs`、`test`、`ci`）。
- **Issue**：タイトルに種別prefixを付ける。本文は`.github/ISSUE_TEMPLATE/`のテンプレート（`機能追加.md`か`バグ修正.md`）を選び、その見出し構成のまま全項目を埋める。調査タスクは`機能追加.md`を使う。
- **PR**：`.github/pull_request_template.md`の見出し構成のまま全項目を埋める。
- **コードのコメント・ドキュメント文字列**：日本語で書く。
