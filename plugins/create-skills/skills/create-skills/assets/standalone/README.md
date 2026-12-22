# {{name}}

{{summary}}です。

## 入れ方

### Claude Code

```text
/plugin marketplace add {{owner}}/skills
/plugin install {{name}}@{{owner}}-skills
```

このリポジトリだけを登録して入れることもできます。両方から入れると二重になるため、どちらか一方にします。

```text
/plugin marketplace add {{owner}}/{{name}}
/plugin install {{name}}@{{name}}
```

### アプリ

[Releases](https://github.com/{{owner}}/{{name}}/releases)から最新のzipを取得し、スキルの設定の画面からアップロードします。新しい版を使うときも、同じようにアップロードし直します。

## 使い方

<!-- 実際に頼む言葉を2〜3個書く -->

## 版の管理

版は`.claude-plugin/plugin.json`の`version`で管理し、[Semantic Versioning 2.0.0](https://semver.org/lang/ja/)に従います。`skills/`を変えるPRで一緒に上げます。`main`に入ると、GitHub Actionsが同じ版のタグとReleaseを作り、zipを添付します。変更点は[Releases](https://github.com/{{owner}}/{{name}}/releases)にあります。
