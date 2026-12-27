# DevConcordの保守ガイド

対象読者はDevConcord自体を開発・保守する人とエージェントです。導入先プロジェクトへ配布・同期する共通規約ではありません。共通原則は[資料一覧](../docs/README.md)、作業・レビュー規則は[AGENTS.md](../AGENTS.md)と[REVIEW.md](../REVIEW.md)を参照してください。

## 依存関係の保守

共通の判断手順は[Dependency Maintenance](../docs/common/dependency-maintenance.md)に従います。実際の設定と解決版は次を正本とします。

| 対象 | 正本・確認先 |
|---|---|
| 通常更新PRの対象・頻度 | [Dependabot設定](../.github/dependabot.yml) |
| 独立監査の対象・頻度・権限 | [依存監査workflow](../.github/workflows/dependency-audit.yml) |
| Pythonの固定依存・監査ツール・インストーラ | [requirements-dev.txt](../requirements-dev.txt)、[requirements-audit.txt](../requirements-audit.txt)、[requirements-bootstrap.txt](../requirements-bootstrap.txt) |
| Nodeの開発ツール・解決版・override | [package.json](../package.json)、[package-lock.json](../package-lock.json) |
| CI実行環境・Action固定SHA・検証内容 | [文書検証workflow](../.github/workflows/docs.yml)、依存監査workflow |

Dependabotの通常更新PR設定だけではGitHub側のalerts/security updates有効化を証明しません。実際の定期run・通知・失敗を確認してください。独立監査はPython/Nodeの依存が対象であり、Actions・OS・ランタイム全体の脆弱性検出を保証しません。

`package.json` にmicromark-extension-math向けのKaTeX overrideが存在する間は、[GHSA-238p-pmpm-9mq7](https://github.com/advisories/GHSA-238p-pmpm-9mq7)の修正版を親依存が通常の解決で取得できるかを週次更新時に確認します。可能になればoverrideを外し、lockfile・数学表現の回帰テスト・Markdownlint・npm監査を再確認してください。未解除の間は親依存との互換性を確認します。この条件は暫定例外の解除とともに削除します。

## 自動検証

Pull Request と `main` への push で、Markdownlint、DevConcord内のMarkdown/HTMLリンク、Agent Skillsのfrontmatter・配置・相対リンク・探索先間の名前重複、管理規約・テンプレートの既知の必須項目と正規評価軸/重み、課題・ADR・リスク・要求状態の定義間整合、Markdown中の個人情報・個人環境情報・秘密らしき値のヒューリスティック検査を行います。対応環境・ツール版・実行マトリクスは文書検証workflowを参照してください。任意形式の課題表の全ID・状態・優先度、実際の要求仕様/ADR、DevConcord資料を導入した外部リポジトリ、AIエージェントが規約に従ったかは検証しません。Markdown上の規約検査は正規資料・テンプレートの静的な整合確認であり、実プロジェクトの適合や設計判断の品質を保証しません。プライバシー検査はMarkdown中の候補検出に限られ、誤検出・見逃しがあるため、ソース/設定を含む専用シークレットスキャナーの代わりにはなりません。導入・同期ヘルパーの決定的なテストと、実AIエージェントを使う手動評価を区別します。Workflowはブランチ保護/rulesetを設定しないため、管理者はGitHub上で `main` へのマージに必要なチェックを設定してください。ローカルでは仮想環境にPython依存を一度インストールしてから次を実行できます。

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-bootstrap.txt
python3 -m pip install -r requirements-dev.txt
python3 scripts/manage_skills.py validate
python3 scripts/validate_docs.py
python3 -B -m unittest discover -s tests -v
npm ci --ignore-scripts --no-audit --no-fund
npm run lint:markdown
```

資料中のコード片には説明用・疑似コードも含むため、すべてのコードフェンスを実行可能なサンプルとは扱いません。実行可能なサンプルを追加する場合は、対象を特定した検証を別途設けます。

これらの静的検査・ユニットテストだけでは、Codex、Claude Code、Copilot等がSkillsを発見・選択・実行する品質を実証できません。実エージェントの対象環境・版・探索パス・権限の確認は[Agent Skills運用ガイド](../docs/agent-skills.md)と[統合シナリオ](../tests/integration/README.md)に従います。
