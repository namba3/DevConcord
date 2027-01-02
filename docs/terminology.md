# DevConcordの用語・表記規約

この索引はDevConcord自身の正式名称と、混同すると意味が変わる概念の対応を示します。一般的な設計原則は[Terminology by Design](common/terminology-design.md)を参照してください。既存の個別ガイドが詳細契約の正本であり、この索引は状態値・文書構造・CLI仕様を再定義しません。

## 1. 設計原則の名称

| 正式名称 | 参照・区別 |
|---|---|
| Terminology by Design | [用語の一貫性](common/terminology-design.md)：文書・コード・利用者接点・検証を横断する意味の整合 |
| Holistic Product Design | [全体最適設計](common/holistic-product-design.md)：機能・処理・操作・設計のつながりを製品全体で確認する原則 |
| UX-Driven Functional Design | [利用者の目的・タスクからの機能設計](application-design/ui-ux-guide.md)。GUI画面の設計だけを指さない |
| Self-documenting Code | [コードの自己説明性](common/ai-assisted-development.md#21-self-documenting-codeへの貢献)。説明文の量ではなく意味・契約の理解可能性 |
| Performance by Design / Robustness by Design / Replaceability by Design / Security by Design | [基本設計原則](common/ai-assisted-development.md)。品質の対象はそれぞれ異なる |
| Observability & Diagnosability by Design | [可観測性・診断可能性](../.agents/skills/devconcord/references/modules/quality/devconcord-observability-design/module.md)。堅牢性の回復保証と関連するが、診断できることと障害から回復できることは別 |
| Docs as Product / Docs by Design / Docs as Code | [ドキュメント設計](common/documentation-design.md)：品質思想、設計時の組込み、継続的な検証・版管理を分ける |
| Durable Information & Minimal Records | [情報の永続化と分離](common/documentation-design.md#24-情報の永続化と分離)：知識と作業報告、正式レポート、共通ガイドとプロジェクト固有情報の区別 |
| UI Component Catalog | [UIコンポーネントカタログ](application-design/ui-component-catalog.md)：共通部品・状態・操作契約と使用例を発見し、製品全体の一貫性を確認する参照資産 |
| Visual Design as Code | [視覚設計のコード化](common/visual-design-as-code.md)：画面設計・操作モック・図解を目的別の編集可能な形式で版管理・検証する |
| Presentation Flexibility by Design | [情報提示の柔軟性](application-design/presentation-flexibility-by-design.md)：情報の意味・機能を維持し、言語や視覚・表示環境の提示を変更可能にする設計 |
| Configuration by Design / Secrets by Design | [設定設計](application-design/configuration-by-design.md) / [秘密管理設計](application-design/secrets-by-design.md)。利用者が調整できる設定値と資格情報・セキュリティ不変条件を区別 |
| Risk-Proportional Skill Application / Verification | [リスク比例型Skill適用と検証](common/ai-assisted-development.md#175-リスク比例型skill適用と検証)。固定的な手順数や品質点数とは別 |

自然文の短縮や日本語訳は文脈が一意なら許容します。ただし原則の列挙・タイトル・正式な参照では上記の名称を使用します。

## 2. 作業管理・要求・検証

| 正規語・識別子 | 意味と境界 |
|---|---|
| Dependency Maintenance / Dependency Governance | [依存の継続保守](common/dependency-maintenance.md) / `lifecycle dependencies` の設計・更新判断workflow。保守責務は専門workflowの選択可否と別 |
| Environment Reproducibility | [環境の再現性](common/environment-reproducibility.md)：環境要件・依存宣言・外部前提と再構築手順を正本化し、対象環境で確認する。継続保守・bit-for-bit再現とは区別 |
| Isolated Experimentation | [実験・検証環境の隔離](common/isolated-experimentation.md)：依存追加や特権が必要な検証を適切な隔離環境へ局所化し、ホストの権限・資源・実機証拠を区別する |
| Dependency Maintenance Loop / Security Update Fast Path | 通常更新を含む継続監視・判断・検証の契機 / 重大な脆弱性の優先的な調査と対応。更新PR作成と実際の修正・配布/展開を区別する |
| Issue Loop / Product Review Loop | [二重の開発ループ](common/holistic-product-design.md)：課題単位の実装・検証 / 主要経路を横断する全体レビュー。Product Reviewは後者の確認活動 |
| Non-Intrusive Testing / `shared` / `dedicated` | [非干渉型テスト](common/non-intrusive-testing.md)。共有・不明環境（既定）では非干渉、明示された専用環境では範囲内の自由な操作。Web UIのHeadlessブラウザー（Chrome / Edge等）とLinux/WSLのXvfbは両モードで検証専用の分離内を自由に操作可能、Windows仮想デスクトップは入力隔離を保証しない。ホストの `config.json` の `gui_testing` は宣言であり、製品設定・OSによる強制隔離ではない。`cross_host_priority` / `force_cross_priority` は確認済みホスト間の設定優先と未指定時適用 |
| 課題（Issue）・`ISS-####` | 具体的な作業・影響・完了条件。[課題表（issue register）](work-management/issue-tracking.md)が正本。Markdown上の行・列を指す issue table とは範囲が異なる |
| 未決事項（Decision）・`DEC-####` | 判断すべき問い。DECの解決はISSの完了を意味しない |
| Blocker（開発阻害要因） | 現在進行を阻害する条件。Blocker解消と課題・判断の状態は別 |
| Risk・`RISK-####` | [将来の不確実な事象と影響](work-management/risk-management.md)。顕在化した問題への対応作業はISSとして追跡 |
| ADR・`ADR-####` | [設計判断とその根拠](application-design/templates/adr.md)。DECの調査・判断進捗の台帳ではない |
| 進化候補・`EVOL-####` | [進化候補表](work-management/templates/EVOLUTION.md)で採否を管理。評価・実装の作業進捗はISS |
| `TASK-####` / `REQ-####` / `NFR-####` | [利用者タスク、機能要求、非機能要求](application-design/templates/requirements.md)の各ID。課題IDや任意タグとは別 |
| Active / Archive | 課題の保管区分。Archiveは終端ISSの任意の保管先で、見送りを解決済みとみなさない。IDと状態、根拠を保持 |
| HANDOFF.md | [再開時の任意の文脈](work-management/templates/handoff.md)。状態・証拠・権限の正本ではない |
| 完了条件 / 受け入れ条件 / 検証証跡 | 作業の終了条件 / 要求を評価する条件 / 実際の検証根拠。成果物が存在することと検証済みであることを区別 |
| プロジェクト完成度評価 / Self-documenting Score（SDS） | [既存10軸の評価](work-management/issue-tracking.md#31-評価軸と重み) / [独立した自己説明性の補助評価](work-management/issue-tracking.md#35-self-documenting-scoresds)。混合・加算しない |

列挙状態値は個別の規約・テンプレートと検証器を正本として照合します。要求の「実装済み」と「検証済み」、ISSの「レビュー待ち」と「完了」、DECの「解決済み」、進化候補の「採用」などを別の状態機械間で同義と扱いません。

## 3. Agent Skills・操作

| 正規語 | 意味と境界 |
|---|---|
| 公開Skill `devconcord` | [Unified Skill](../.agents/skills/devconcord/SKILL.md)：公開・配布するパッケージは一つ |
| 内部module / workflow / 論理コマンド | 専門Markdownの単位 / 作業手順 / [ルーターの選択入口](../.agents/skills/devconcord/references/routing.md)。内部module IDは独立の公開Skill名や権限ではなく、論理コマンドはシェルCLIと区別 |
| User Scope / Project Scope | [導入範囲](agent-skills.md)の区別。ユーザー単位の配置とプロジェクト共有用の配置を同一視しない |
| Design-to-Repository Bootstrap / Adoption | 設計入力から新規構成する作業 / 既存プロジェクトへの初回導入。[導入ガイド](getting-started.md)を参照 |
| 資料Synchronization / Skillパッケージのsync | 導入済み共通資料の差分適用と、Skill配布CLIの同期は別の操作。資料のprovenanceとSkillのmanifestも別の正本 |
| Plan / dry-run / apply | 読み取り専用の計画・差分提示と、明示的に許可された変更を区別。推奨・検証・承認は互いの代替ではない |
| REVIEW.md / 旧REVIEWS.md | 正式ファイル名と読み取り互換の旧名。既存導入先の移行・参照を保護する |

外部仕様、CLI引数、状態値、ソースの既存識別子、履歴・fixtureの意図的な別名を表記統一目的で変更しません。既存の別名を受理する例は、正規語に直す対象ではなく互換性の検証対象です。
