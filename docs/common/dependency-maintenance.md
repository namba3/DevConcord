# Dependency Maintenance（依存関係の継続保守）

依存を採用した時点で、その更新・脆弱性対応・サポート終了への対応も製品の保守責務になる。最新版への一括更新ではなく、使用中の依存を把握し、セキュリティ上の必要性と変更リスクを判断し、更新後の製品を検証する。Security by DesignとReplaceability by Designを運用に接続する。既存の [Dependency Governance](../../.agents/skills/devconcord/references/modules/lifecycle/devconcord-dependency-governance/module.md) が判断手順であり、ここではその継続的な実行契機と完了条件を定める。

## 1. 対象と基準

対象は直接・推移依存、開発/テスト/ビルド用依存、コンパイラ・SDK・ランタイム、native/FFIライブラリ、Git依存・vendored code、コンテナベース、GitHub Actions等のCIツール。対象製品の実行・配布・開発環境と、依存の取得元・固定版・解決済み版・有効feature・対象OS/アーキテクチャを区別する。例：Cargo.tomlの制約だけではCargo.lockで実際に選択された全crateの版を判断できない。

- アプリケーション・配布物では対応するlockfileや固定版、ビルド構成を再現可能なように管理する。ライブラリは公開する互換範囲とCIで解決した版を区別し、不要な厳密固定を利用者へ強制しない。外部サービス等は取得可能な版・サポート情報を確認する。
- 既存manifest、lockfile、CI、依存グラフ、既存SBOM等を正本として利用する。実際の成果物やOSに含まれる依存が別なら補う。新たな手書き全依存台帳は強制しない。
- 新規の依存は必要性、提供者、ライセンス、署名/ハッシュ等の取得元検証、保守・サポート、脆弱性、ビルド/更新時の権限を確認する。利用者データに触れる依存とCIだけの依存の信頼境界は異なるが、開発時のみでも供給網を侵害し得る。

## 2. Dependency Maintenance Loop

| 契機 | 最低限の確認・対応 |
|---|---|
| Bootstrap / Adoption | 既存manifest/lockfile・アドバイザリ監視・更新頻度・検証/責任者・未対応環境を確認。自動化の可否と範囲を決める |
| 開発セッション開始時 | 既存のセキュリティ警告・未完了の依存課題・最後に成功した監視時刻を確認。新しい重大リスクや監視期限超過がある場合は実際の監査を試みる。毎回全依存の詳細調査・更新はしない |
| 通常保守 | 週次を推奨初期値として利用可能な版、サポート終了、非互換・保守状況を比較。製品に応じ周期を調整し、更新を個別の検証可能な変更にする |
| セキュリティ監視 | アドバイザリ発生時の検出と、日次を推奨初期値とする独立した定期監査を組み合わせる。週次通常更新を待たない。取得失敗・古いDB・停止したスケジュールは未確認 |
| manifest/lockfile、toolchain、build/CI、配布構成変更時・リリース前 | 実際に変更・配布する依存グラフ、環境、監査情報の鮮度、互換性と検証を再確認 |
| 重大な警告・侵害情報の受領時 | 下記Security Update Fast Pathへ。到達性・影響が不明な重大警告の調査を先送りしない |

自動化のない環境では上記を既存の定期保守作業と担当者に割り当てる。監視契機の存在だけで検出・対応が実行済みとはみなさない。Bot/CIは発見・PR・検証に使い、適用・配布・権限・頻度・費用・通知先は導入先の明示的な委任と運用条件に従う。既存の開発予算やIssue Loop/Product Review Loopを無断で拡大しない。

## 3. Security Update Fast Path

1. **確認**：CVE/GHSA/RUSTSEC等の公式アドバイザリ、affected/fixed version、公開/更新日時、出典、実解決版・依存経路、有効feature・対象OS・露出と信頼境界、既知悪用を確認する。同一事案をID別に重複起票しない。CVSSだけで機械的に判定しない。到達性が未確認なら安全としない。
2. **優先度付け**：実悪用、重大な影響、公開攻撃面、秘密/権限やビルド経路の侵害があれば即時調査し、通常更新より優先する。確認済み重大リスクの一次対応は当日（目安24時間以内）、高影響は原則7日以内の解消/軽減、その他は原則30日以内の評価を初期目安とし、実際のSLAは製品と利用環境で決める。期限付きの対応責任者と次回確認を明記する。これは無条件の修正完了保証ではない。
3. **封じ込め/修正選択**：最小の修正済み版を優先候補とし、必要なら親依存更新・機能無効化・隔離・置換・削除を比較する。パッチなし、更新破壊、供給元侵害の疑いの場合は安全に軽減する案と判断を早急に提示する。重大リスクを含む製品を、通常リリースへ無条件で進めない。実稼働停止や秘密失効等は別途必要な権限を確認する。
4. **独立変更**：セキュリティ修正は無関係な機能追加・大規模リファクタリング・通常更新の一括PRと分離し、必要なtransitive差分を明記。破壊的更新は実際の契約・データ移行を検査し、代替や前進修正を評価する。古い脆弱な版への安易なロールバックは行わず、安全な復旧策と残余リスクを示す。
5. **再検証と配布確認**：修正版への解決をlockfile等と再監査で確認。影響する経路、回帰、信頼境界、成果物、利用環境を検証し、ソース/PRの修正・リリース・展開済みの状態を分ける。ソース上で解消しても既存配布物や稼働環境が未更新なら対応完了としない。
6. **未解消の扱い**：有効な修正がない、互換性破壊、テスト障害、監視障害、未確認の場合は、既存の課題表・リスク記録に根拠・対象版・軽減策・責任者・次回確認/期限、承認者（例外時）を記録。抑制/例外は限定的かつ期限付きとし、定期的に再評価する。例外が脆弱性の解消を意味することはない。

緊急性を理由にテスト・署名/取得元・承認境界を省かない。安全に自動修正できないときはその時点の軽減案を提示し、無関係な安全な作業だけを続ける。

## 4. 通常更新と検証

- Patch/minorであっても互換性を保証しない。リリースノート、license変化、トランジティブ依存増減、サポートOS/MSRV、公開契約への影響を確認する。関連する低リスク更新は小さくまとめられるが、重大変更・major・ABI/データ移行は分離する。新しい版の存在を更新理由とせず、必要なら現行維持/置換/除去を選ぶ。
- 未関係依存まで無差別に最新化するコマンド、強制修正、検証の抑制、未知の取得元への切替を避ける。lockfile差分をレビューし、意図しない依存・取得元・権限・licenseの変更を検出する。
- 更新前後のbuild/test、静的解析、セキュリティ監査（DB更新・ツール版・対象範囲）、必要に応じ実アプリの主要操作・実ネットワーク/FFI・移行・性能比較を行う。Win/Linuxなどサポート環境とfeatureの組合せを保ち、未実行は未検証。単なるバージョン更新やスキャナの成功だけで安全とはしない。
- 依存の変更が重要機能・UIへ影響する場合は[Holistic Product Design](holistic-product-design.md)の代表経路を実機で確認する。新機能開発からの独立PRと既存のレビュー/マージ運用を利用する。BotによるPR生成は自動マージ・リリースの許可ではない。
- 既存課題表に実在する対応作業を記録し、リスク承認・重要な採用判断はリスク記録/ADRに接続する。記録例：依存名と実解決版・影響対象、advisoryと根拠日時、対応期限・修正版候補、検証証拠、残余リスク、配布/展開の状態。新台帳・新しい完成度評価軸は設けない。

## 5. ツール選択と導入例

ツールの対象ecosystem・対応プラン・外部送信される情報、権限、版と動作を確認して選択する。以下は初期例であり、全プロジェクトへ機械的に同じ設定を配布しない。既存の同等機能を尊重する。

| 対象 | 例 | 注意 |
|---|---|---|
| GitHub | Dependabot alerts / security updates / version updates、Renovateなど | [Dependabot設定](https://docs.github.com/en/code-security/concepts/supply-chain-security/about-the-dependabot-yml-file)は通常更新PRを設定できるが、設定ファイルだけでalerts/security updatesが有効とはいえない。[設定](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/configure-security-updates)と実際の正常稼働/対応ecosystemを確認。通常更新のcooldownを緊急修正へ適用しない |
| Rust | [RustSec](https://rustsec.org/)、cargo-audit、cargo-deny、Cargo.lock、cargo tree | 複数target/features・native dependency・toolchainの監査範囲を区別。修正例は `cargo update -p <crate> --precise <fixed-version>`、差分と `cargo test --locked` 等を確認。実名・版・互換性を確認して実行 |
| Python | [pip-audit](https://github.com/pypa/pip-audit)、固定requirements/lock | 依存解決済み範囲と検査不能・スキップを明示。監査用ツールも依存として保守 |
| JS/TS | npm audit / pnpm audit、lockfile | dev/build依存も対象。無差別な `audit fix --force` は避ける |
| OS画像・native・SDK | 公式vendor advisory、OS/OCI scanner、SBOM | アプリのパッケージ用監査だけでは対象外。取得元/サポート状況を確認 |
| 危険度の根拠 | [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)、vendorのadvisory、OSV等 | CVSS・悪用実績・影響資産・露出・対策状況を区別。catalogに無いことは非悪用の保証でない |

自動化を構成するときは、保守用PRを対象リポジトリに限定し、CIは最小権限・信頼できる更新元で動かす。スキャナ自体の依存とCI action/toolchainも保守対象にする。定期監査の失敗時にはログと最後の成功時刻を確認し、必要な対応を既存課題で追跡する。CIを使えない場合は代替の手動/ローカル監査を記録し、利用不能を「脆弱性なし」としない。

### DevConcord自身の設定

DevConcordリポジトリでは [Dependabot設定](../../.github/dependabot.yml) でpip、npm、GitHub Actionsの週次通常更新PRを設定し、[依存監査workflow](../../.github/workflows/dependency-audit.yml) ではPythonの開発・監査用requirementsとNodeの固定lockfileの脆弱性照会を日次・関連PR/pushで実施する。失敗を許容する設定や自動マージは置かない。これはPython/Node依存の監査であり、Actions自身、OS/ランタイム全体の脆弱性検出を保証しない。CI Actionは確認済みのタグに対応する完全なcommit SHAで固定し通常更新PRの対象とする。Pythonのインストーラも requirements-bootstrap.txt で固定する。初回のCI監査ではrunner付属pip 25.0.1の脆弱性を検出したため、[pip 26.3.1](https://pypi.org/project/pip/26.3.1/)に置き換え、監査除外をせず再検証する。GitHub側のalerts/security updates有効化や実際の定期run/通知権限は設定と実測を別確認する。外部導入先には対象言語・既存CIに適合させ、無断でWorkflowやGitHub設定を変更しない。

今回の導入に伴い、Markdownlint toolingをpackage.json/package-lock.jsonに移し、旧0.23.3の解決で発見したmarkdown-itとsmol-tomlの既知脆弱性を0.25.0への対象限定更新で解消する。KaTeXについては依存元micromark-extension-mathの指定範囲内では修正版が解決できないため、当該親依存だけに修正版0.18.2のoverrideを置く（[GHSA-238p-pmpm-9mq7](https://github.com/advisories/GHSA-238p-pmpm-9mq7)）。この非互換範囲への上書きは暫定措置であり、通常のMarkdownlint・数学表現の回帰テストで確認し、上流の対応版が出た次の週次確認で解除/再評価する。無差別なoverrideや強制修正ではない。
