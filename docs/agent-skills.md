# Agent Skillsの導入・同期・検証

この資料はUser Scopeを標準とするAgent Skillsの運用リファレンスです。チーム共有・CI・バージョン固定等ではProject Scopeも利用できます。初回導入の実行例は[はじめての導入と運用](getting-started.md)を参照してください。

## Skills

公式の公開Skillは [`devconcord`](../.agents/skills/devconcord/SKILL.md) 一つです。24個の従来ワークフローは `references/modules/` 以下の専門Markdownへ移行し、各モジュールは独立したSkillではありません。全コマンド・自然言語ルーティング・モジュール対応は[ルーター](../.agents/skills/devconcord/references/routing.md)を参照してください。

主な論理コマンド:

| 目的 | コマンド例 |
|---|---|
| 設計の探索・作成・改善 | `devconcord design explore/create/evolve` |
| 課題実装・反復・安定化 | `devconcord develop issue/iterate/stabilize` |
| 未決判断・阻害要因の調査/解消 | `devconcord decide scan/investigate/compare/recommend/resolve`; `devconcord develop unblock` |
| リポジトリレビュー・影響・ギャップ | `devconcord review repository/impact/gap/product` |
| テスト設計・原因診断 | `devconcord verify test-design`; `devconcord diagnose root-cause` |
| 品質専門領域 | `devconcord quality performance/robustness/security/replaceability/observability/ux/documentation` |
| 互換性・リリース・依存 | `devconcord lifecycle compatibility/release/dependencies` |
| 課題表の監査・アーカイブ・復元 | `devconcord manage issue inspect/archive/restore` |
| Bootstrap・Adopt・Sync・Guidance・Reference | `devconcord manage bootstrap/adopt/sync/guidance/reference` |
| エージェント評価 | `devconcord evaluate agent` |

長期・複雑な作業の再開では、既存HANDOFFを`develop issue`または`develop iterate`の補助情報として確認し、現在の課題表・実装・検証と照合します。新規作成または許可された移設では課題表と同じディレクトリに配置し、既存ファイルを複製しません。引継ぎは任意であり、作業権限や証拠の正本にはなりません。

[Dependency Maintenance](common/dependency-maintenance.md)は通常更新と重大な脆弱性対応を継続する運用契約です。`lifecycle dependencies` はその判断・対応に利用できる任意workflowであり、警告への基本対応自体を任意にしません。

これらはSkill内の論理指示であり、シェルコマンドや全エージェント共通のネイティブSlash Commandではありません。明示コマンドと自然言語は同じリスク比例ルーターを通り、モジュール選択は権限を拡大しません。Compatibility Migration、Release Engineering、Dependency Governanceは実際に関係する場合のOptional workflowです。

### 旧Skillインストールの移行

統合前の公式24名だけを旧Skill候補として認識します。名前の接頭辞だけでは削除対象とせず、管理記録、現在の導入先ハッシュ、DevConcord source identity、完全なsource commit、記録されたsource tree hashを照合します。確認できない管理済み記録は削除せず、診断として残します。未管理の似た名前、別source、ローカル変更は削除しません。旧Skill群が導入されている環境は、対象Scopeごとにまずdry-runします。Project Scopeでは `--target` を指定します。出力は操作段階（`PLANNED` / `APPLIED` / `BLOCKED` / `RECOVERY REQUIRED`）と移行内容の状態（`COMPLETE` / `PARTIAL` / `BLOCKED`）を区別します。dry-runは `Operation: DRY RUN`、適用時の予測、`Changes applied: NO` を示します。安全な変更がある場合は `--apply` 付きで再実行し、変更がなければ適用不要と表示します。dry-runで削除予定を削除済みと表示せず、`APPLIED` はtransaction完了後に導入先とmanifestを再検証してから報告します。`PARTIAL` は移行操作が成功していても、保護・保留された旧Skillが残る状態です。前提競合は`BLOCKED`、未解決journalは`RECOVERY REQUIRED` として扱い、同じScope/targetの `recover` を先に実行します。既存CLIとの互換性を保ち、部分移行だけを理由に終了コードは変更しません。

```sh
python3 scripts/manage_skills.py migrate --scope user
python3 scripts/manage_skills.py migrate --scope user --apply
python3 scripts/manage_skills.py migrate --scope project --target ~/projects/my-app
```

複数agentの探索先に統合Skillが置かれ、Copilotから重複発見され得る構成は既定で拒否します。dry-runで対象先と警告を確認し、重複を理解した場合だけ `--allow-duplicate-discovery` を明示します。この許可はmanifestに記録され、Copilotの優先順位や実機での選択を保証するものではありません。移行先のagent組み合わせはCodex、Claude Code、Copilot CLIとその全組み合わせで検証されていますが、ホスト上の実際の発見・選択は別途手動評価が必要です。

```sh
python3 scripts/manage_skills.py migrate --scope user --allow-duplicate-discovery
python3 scripts/manage_skills.py migrate --scope user --allow-duplicate-discovery --apply
```

導入先ハッシュが旧manifestと一致し、source identity・commit・記録済みsource hashも検証できる管理済みSkillだけが削除対象です。ローカル編集、manifestのみの記録、未管理ディレクトリ、既存トランザクションは保護され、競合時は停止します。結果には対象scope/agent、削除予定・削除済み、保護理由、次の安全な操作を表示します。完全に削除され、全探索先とmanifestに記録が残らない旧公式Skillのduplicate-discovery許可だけを、Skill削除と同じjournal付きmanifest更新で整理します。管理外コピー・残存記録・別名の許可は保持します。`doctor` は全体状態・重要な問題・次の安全な操作を先頭に表示した後、詳細診断を続けます。User Scopeの残存状態を常に診断し、`--target` 指定時はProject Scopeも読み取り専用で診断します。適用後の失敗は `recover` でjournalを検査し、rollbackまたは完了状態を確認してください。`install`/`sync` は統合パッケージ全体を扱い、旧 `--skills` 引数は `migrate` の案内付きで拒否されます。

## User Scope

User Scopeは、個人のローカル環境でSkillsを複数プロジェクトから使う標準方式です。Skillをインストールしても個々のプロジェクトへファイルやmanifestを作りません。

| 対象エージェント | ユーザースコープの配置先 | 公式仕様上の範囲 |
|---|---|---|
| OpenAI Codex | `~/.agents/skills/` | [Codex Skills](https://developers.openai.com/codex/skills)で案内されるローカルユーザーの探索先 |
| GitHub Copilot CLI | `~/.agents/skills/` | [Copilot CLI Skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)で案内される個人Skillsの探索先。`~/.copilot/skills/`も利用でき、DevConcordは内容を変更せず同名Skillを検出する |
| Claude Code | `~/.claude/skills/` | [Claude Code Skills](https://code.claude.com/docs/en/skills)の個人Skills。このマシンのセッション向けで、Cowork/cloud session等とは共有されない |

CodexとCopilotに共通するSkillは一つの `~/.agents/skills/` パッケージとして管理し、Claude Code用は `~/.claude/skills/` に複製します。Copilotの`~/.copilot/skills/`にある同名SkillはCopilot側の探索順に従い、DevConcordは上書きしません。Copilotが`~/.agents/skills/`と`~/.claude/skills/`の両方を探索する可能性もあるため、重複可否はエージェント・版ごとに確認してください。ベンダーが同名Skillの優先順位を共通化しているとは限りません。

一度だけDevConcordの実際のGit checkoutをユーザー設定へ登録します。絶対パスは `~/.devconcord/config.json` に保存され、プロジェクトのSkill、manifest、provenanceへコピーしません。

```sh
python3 scripts/manage_skills.py config set-source \
  --source-root /absolute/path/to/DevConcord
python3 scripts/manage_skills.py config show
```

既存のsource設定は無断で上書きされません。検証して意図的に変更するときだけ `set-source --replace` を使います。同じ設定ファイルのGUIテスト方針（schema 2 `gui_testing`）は保持し、sourceのみのschema 1も読み取れます。破損・未知のスキーマは自動修復せず内容を確認してください。Windows、WSL2、コンテナ、リモート実行環境は別々のユーザーホーム・ファイル権限を持つ場合があり、各エージェントから同じローカルcloneを読めるとは限りません。

GUIテスト方針の設定は所有者が `config set-gui-testing` で行い、`config gui-effective --display-host <agent|windows|unknown>` で読み取り専用の実効判定を行います。GUI設定だけであればsource登録を先に行う必要はありません。Web UIではHeadless Chrome / Edge＋Playwright等を第一選択とし、検証専用の隔離ブラウザー内の操作に `dedicated` 指定は不要です。[Non-Intrusive Testing](common/non-intrusive-testing.md#環境ごとの指定)を参照してください。

User ScopeのSkillsと管理情報は次のように分離されています。非DevConcord SkillやDevConcord管理外の名前は管理対象にせず、変更・削除しません。

| 用途 | 配置先 |
|---|---|
| Codex/Copilot Skills | `~/.agents/skills/` |
| Claude Code Skills | `~/.claude/skills/` |
| ユーザー設定（source・GUIテスト方針） | `~/.devconcord/config.json` |
| manifest・lock・transactions | `~/.devconcord/skills-manifest.json`、`skills.lock`、`skills-transactions/` |

Copilot CLIが公式にサポートする`~/.copilot/skills/`は別の個人探索先です。DevConcordはそこへSkillsを導入・同期・削除しませんが、同名のSkillがある場合はUser Scopeの導入・検証を停止して、既存内容を保護します。CopilotではプロジェクトSkillsが個人Skillsより優先されるため、同名時は`doctor --target <project>`でも診断してください。

`doctor --target <project>` はUser Scopeと指定Project Scopeを独立して診断し、片方の失敗で他方の結果を隠しません。既定ではScopeごとの概要の後に詳細を表示します。`--summary` は同じ検査を実施したまま詳細表示だけを省略します。旧Skillの管理状態、導入先hash、source provenance、重複発見リスク、不要な旧名allowance候補を表示します。読み取り専用であり、保護されたSkillの削除やallowance整理は行いません。これは静的な名前・配置・manifest診断であり、エージェントの実際の選択順位を示しません。

### ローカルDevConcord資料の参照

`devconcord`のReference moduleはAIエージェント向けの共通参照インターフェースです。各内部ワークフローは必要な資料パスと、その資料が必須か任意かを決めます。別Skillの自動選択・呼び出しはエージェント間で保証されないため、統合パッケージ名 `devconcord` を渡します。コマンドは登録済みDevConcordソースcheckout内のスクリプトを絶対パスで起動します。作業中の導入先リポジトリにDevConcord checkoutがあるとは仮定しません。以下の`/absolute/path/to/DevConcord`は実環境のcheckoutに置き換えてください。

```sh
python3 /absolute/path/to/DevConcord/scripts/manage_skills.py reference \
  --skill devconcord \
  --path docs/common/documentation-design.md \
  --revision installed
```

CLIは `~/.devconcord/config.json` の `source_root` を使い、設定されたローカルcheckoutから資料を読みます。`installed` は `--skill devconcord` で指定した統合パッケージのmanifest記録を使います。旧manifestでは旧Skill名の既存記録も読み取り互換として利用できます。共通参照Skill自身や別Skillのコミットへ代替してはいけません。User Scopeでは `--target` なしが既定です。Project Scopeでは `--scope project --target <target-repository>` を追加し、そのプロジェクトのmanifestを使います。各Scopeのmanifestは独立しています。

| revision | 参照内容と保証 |
|---|---|
| `installed`（既定） | 統合Skillパッケージのmanifestに記録されたコミットから読みます。導入先Skillのハッシュと、そのコミットのGit Skillツリーハッシュをmanifestと照合し、source identityとコミットのローカル存在を検証します。現在のHEADとの祖先関係や無関係な現在のSkillの状態は要求しません。`source_dirty=true`は厳密な版固定を証明できないため拒否します。 |
| `head` | 設定済みcheckoutの現在のコミットから読みます。未コミット変更を含まず、導入済みSkillとの版一致は保証しません。 |
| `working-tree` | checkoutの現在の作業ツリーから読みます。未コミット・未追跡の内容を含むことがあります。導入済みSkillとの版一致は保証しません。 |

Skills内のGitHub `main`リンクは閲覧用で、導入済みSkillより新しい内容を示す場合があります。版固定された正本の資料は、上記CLIでローカルGit checkoutから参照してください。オンライン資料へ自動的に切り替えることはありません。

全モードで設定とパス許可範囲を検証し、参照元のsource identityを出力します。`installed`ではmanifestのidentityを設定済みsourceと照合します。Gitコミットを読むモードは、そのコミットのtreeで `100644` / `100755` の通常ファイルだけを許可し、symlink・submodule・directoryを拒否します。`working-tree`はファイルシステム上のsymlinkとcheckout外への脱出を拒否します。どのモードもネットワークから資料を取得しません。成功時のstdoutには参照元・版・パス・本文が含まれます。失敗時は非ゼロ終了とstderrの診断を返し、stdoutに成功メタデータや部分本文を出しません。

この照合はmanifest、導入先Skill、設定済みローカルGitオブジェクトの内部整合性を確認します。manifest全体とその記録を協調して改ざんする攻撃者への暗号学的な真正性保証ではありません。また `source_tree_sha256` はSkillツリーの内容を照合するため、Skill本体が同じで資料だけが異なる複数コミットを区別しません。manifestの `source_commit` が参照するコミットは設定済みローカルGitリポジトリ内に存在する必要がありますが、現在のHEADとの祖先関係は参照の前提ではありません。manifest自体を信頼できない場合はこの参照機構の保証範囲外です。

設定ファイル欠落・不正、checkoutやスクリプトの欠落、統合Skillパッケージの未導入、壊れたmanifest、ローカルSkill編集、source identity不一致、コミット欠落、ファイル欠落、権限不足、無効なパス、またはローカルファイルへアクセスできない実行環境では参照に失敗します。HEADやオンライン最新版へ黙って切り替えず、取得していない資料を読んだと主張してはいけません。必須資料なら安全に停止し、任意資料なら失敗を報告して自己完結したワークフローを続けられるか判断します。CLIの具体的な診断と設定手順は `manage_skills.py` とこのガイドを参照してください。

## 配置とエージェントの共用

Skillsは作業時に必要な手順だけを選択的に読み込む標準形式のワークフローです。公式Skillの正本はDevConcordの `.agents/skills/devconcord/SKILL.md` に一つだけ置き、専門ワークフローは同じ配布パッケージ内の通常Markdownにします。

以下の表は **Project Scope** でリポジトリ内にSkillを配置する場合の探索先です。User Scopeの配置先は前節を参照してください。

| エージェント | リポジトリ探索先 | 導入方法 |
|---|---|---|
| OpenAI Codex | `.agents/skills/` | `--agent codex` または `--agents` |
| GitHub Copilot | `.agents/skills/` と `.claude/skills/` 等 | `--agent copilot` または `--agents` |
| Claude Code | `.claude/skills/` | `--agent claude` または `--agents`（正本からコピーを生成） |

Skill本体は `.agents/skills/` に一つだけ置き、agent名をSkillの所有者にしません。manifest schema 2は配置パッケージごとの共有agentとSkill出典を記録します。

| 利用エージェント | 配置 |
|---|---|
| Codex / Copilot / Codex + Copilot | `.agents/skills/` 一つを共有 |
| Claude Code / Claude Code + Copilot | `.claude/skills/` 一つを共有 |
| Codex + Claude Code | `.agents/skills/` と `.claude/skills/` に同内容を生成 |
| Codex + Claude Code + Copilot | 上記二箇所。Copilotから重複発見される可能性があるため明示opt-inが必要 |

Copilotが複数のSkill探索先を実際に発見するかはホスト・版ごとに確認し、Claude Codeのsymlink等の挙動を他エージェントに一般化しません。管理ツールはCopilotがmanifest上で有効な場合、今回指定していない配置先も含めて選択パッケージの操作後配置を比較します。段階的に `Claude + Copilot` を導入した後にCodexを追加する場合も、同名コピーを検出して止めます。異なる内容の同名Skillはopt-inで回避できません。同一内容の重複だけ、実機の挙動を確認したうえで `--allow-duplicate-discovery` により明示許可できます。許可はmanifestのSkill名・配置先ペアとして記録され、同じ配置先の再実行で失われません。片方だけを更新して内容がずれた場合は同期を拒否し、両方を同時に更新してください。

## 導入・同期

以下はDevConcordのcloneを `~/projects/devconcord`、対象を `~/projects/my-app` とする例です。まず `--apply` なしで計画を確認します。これは既定のdry-runで、ファイルを変更しません。

### User Scopeの導入・同期

DevConcord cloneのルートから実行します。`--scope user` を指定し、`--target` は付けません。`--apply` のない操作はdry-runです。

```sh
python3 scripts/manage_skills.py install \
  --scope user --agents codex copilot
python3 scripts/manage_skills.py install \
  --scope user --agents codex copilot --apply
python3 scripts/manage_skills.py validate --scope user
```

Claude Codeだけに導入する場合は `--agent claude` を選びます。Codex/Copilot用の `.agents/skills/` とClaude用の `.claude/skills/` を同時に公開するとCopilotに重複して見える可能性があります。実機で挙動を確認し、必要な場合に限り `--allow-duplicate-discovery` をdry-runと適用の両方へ指定してください。`sync --scope user` はmanifestに記録されたSkillsとagentを既定で対象とし、dry-runの後 `--apply` を指定します。

### Project Scope

以下はDevConcordのcloneを `~/projects/devconcord`、対象を `~/projects/my-app` とするProject Scopeの例です。既存CLI互換のため `--target` だけを指定してもProject Scopeですが、新規コマンドでは明示的な `--scope project` を推奨します。まず `--apply` なしで計画を確認します。これはdry-runでファイルを変更しません。

```sh
python3 ~/projects/devconcord/scripts/manage_skills.py install \
  --scope project --target ~/projects/my-app --agent codex
```

表示された対象・変更内容を確認した後、同じコマンドに `--apply` を追加してインストールします。統合パッケージ全体が常に対象です。既に導入したSkillの更新もdry-runで確認し、意図したものだけを適用します。

CodexとCopilot、またはClaude CodeとCopilotが同じSkillを使う場合は一回だけ導入し、同じ配置パッケージを共有します。

```sh
python3 ~/projects/devconcord/scripts/manage_skills.py install \
  --target ~/projects/my-app --agents codex copilot
python3 ~/projects/devconcord/scripts/manage_skills.py install \
  --target ~/projects/my-app --agents claude copilot
```

CodexとClaude Codeは探索先が分かれているため、別々の配置へ同じSkillを生成できます。3エージェント併用はCopilotが両方の探索先から同名Skillを見つけ得ます。動作を実機で確認し、重複を許容する場合に限り、dry-runと適用の両方で `--allow-duplicate-discovery` を明示します。

```sh
python3 ~/projects/devconcord/scripts/manage_skills.py install \
  --target ~/projects/my-app --agents codex claude copilot
```

同期もdry-runで確認してから適用します。

```sh
python3 ~/projects/devconcord/scripts/manage_skills.py sync \
  --scope project --target ~/projects/my-app --agent codex
python3 ~/projects/devconcord/scripts/manage_skills.py sync \
  --scope project --target ~/projects/my-app --agent codex --apply
```

意図した出典変更や巻き戻しは、出典とローカル編集を確認した後に限り `rebind-source` を明示します。rebindもローカル編集の上書きは許可せず、`--apply` が必要です。

```sh
python3 ~/projects/devconcord/scripts/manage_skills.py rebind-source \
  --scope project --target ~/projects/my-app --agent codex
python3 ~/projects/devconcord/scripts/manage_skills.py rebind-source \
  --scope project --target ~/projects/my-app --agent codex --apply
```

## 出典・manifest・ローカル変更保護

初回導入時は `.devconcord/skills-manifest.json` にSkillごとの出典識別子・完全コミットSHA、出典ツリーと導入済みツリーのSHA-256を記録します。HTTPS/SSHのscheme差やremote名変更（単一remoteの場合）は正規化し、credential・query・fragmentを識別子へ含めません。remoteのないローカルGit cloneはGit common directoryのパスを一方向SHA-256化して識別します。同じremote・履歴だけでも出典の真正性を暗号学的に証明するものではないため、更新元を信頼できることは利用者が確認してください。

User Scopeでもmanifest schema 2とhash version 2を使いますが、User Scopeのmanifestは `~/.devconcord/skills-manifest.json` です。Project Scopeの `.devconcord/skills-manifest.json` とは独立し、対象プロジェクトには個人固有パスやglobal manifestを記録しません。remoteがないUser Scope sourceはGit root historyに基づく安定した識別子を使うため、同じ履歴を持つcloneを移動して `config set-source --replace` で再登録してもパス差だけでSkillの出典が変わりません。Project Scopeの既存識別子方式は維持します。

通常同期は、記録された出典識別子、完全コミットSHAの存在と祖先関係、記録コミット時点のSkill内容と記録された出典ツリーハッシュ、導入先のローカルハッシュをそれぞれ検査します。同じ出典からの同一コミットまたは前進だけを許可し、別remote、巻き戻し、分岐、欠落/浅い履歴、比較基準不一致、ローカル編集、dirty sourceは止めます。fetch / unshallow / reset は行いません。出典URL/remoteの識別子は信頼の暗号学的証明ではなく、リモート所有権・commit署名検証も実施しません。`guidance-provenance.md` は共通ガイド資料の記録であり、Skill導入記録には使用しません。

manifest schema 2はファイル内容・種類とGitが記録する実行可能ビットをSkillの出典同一性に使います。POSIXの通常パーミッションやディレクトリ権限は含めないため、`chmod 600` と `chmod 644` のような環境差で別Skillとは判定しません。実行可能ビットは識別対象で、モードを信頼できる環境では導入先の変更も保護します。WindowsやGitの `core.fileMode=false` など、実行属性を信頼・観測できない環境ではGit treeの属性を基準にし、ローカル実行属性の変更検出が限定されます。シンボリックリンクと特殊ファイルは引き続き拒否します。旧manifest records（hash version 1、またはversionのないschema 2記録）を読み込み、対象を検証して次の適用時にversion 2へ更新します。schema 1全体も従来どおり保護的にschema 2へ移行します。

remoteを照合できない、複数remoteから現在の出典を選べない、記録基準コミットのSkill内容が記録ハッシュと一致しない場合は通常同期を止めます。導入先でSkillが編集されている、管理記録がない同名Skillがある、別の探索先と衝突する場合は上書きしません。内容を確認してローカル変更を退避・統合するか、衝突する配置を一つに整理してから再実行します。

## 中断した操作の回復

適用は対象リポジトリ内の排他ロックとトランザクションジャーナルを使い、パッケージ内容を検証してから置換し、最後にmanifestを更新します。コマンドが異常終了した場合、次のinstall/syncは残った処理を検知して停止します。まずdry-runで対象と状態を確認してください。

```sh
python3 ~/projects/devconcord/scripts/manage_skills.py recover --scope user
python3 ~/projects/devconcord/scripts/manage_skills.py recover --scope user --apply
python3 ~/projects/devconcord/scripts/manage_skills.py recover --target ~/projects/my-app
python3 ~/projects/devconcord/scripts/manage_skills.py recover --target ~/projects/my-app --apply
```

`skills.lock` が残っていて、対応プロセスが停止済みと確認できた場合だけ `recover --apply --force` を使用します。回復はジャーナル・バックアップ・現在の内容が整合するときに限ります。不明または破損したジャーナル、ジャーナル作成前の孤立ステージング、外部変更、バックアップ欠落時は自動削除・上書きせず停止し、手動調査が必要です。異なるファイルシステムを跨ぐ置換は拒否します。OS/電源障害に対する全ファイルシステムでの完全原子性は保証しません。

## 検証とトラブルシューティング

導入前にSkillの本文・同梱ファイル・出典を確認してください。インストーラーはSkill内のスクリプトを実行しませんが、Skill本文はエージェントへ指示を与えるため、信頼できない出典を信頼済みコードや安全な指示とみなしてはいけません。dry-runは対象ファイルと衝突を確認するもので、Skill内容の安全性を保証するものではありません。

Skillの発見品質（名前・frontmatter・目的を示すdescription）、選択品質（適用条件と非適用範囲）、実行品質（安全な手順、成果物、検証、結果報告）を別々に評価します。説明文が適切でSkillが発見されても、AIの実行結果が正しいとは限りません。共有Skillではベンダー固有のpermission frontmatterを使わず、Markdown参照がSkill配布単位内に解決することを確認します。

DevConcordルートで `requirements-dev.txt` の依存が導入済みのPython仮想環境を有効にして実行します。

```sh
cd ~/projects/devconcord
python3 scripts/manage_skills.py validate
python3 scripts/manage_skills.py validate --scope user
python3 scripts/manage_skills.py validate --scope project --target ~/projects/my-app
python3 scripts/validate_docs.py
python3 -B -m unittest tests.test_agent_skills tests.test_manage_skills -v
```

`validate --scope user` と `validate --scope project --target ...` は各scopeのmanifestとSkill実体のハッシュ、記録されていない/欠落したSkill、探索先の名前衝突を照合します。引数なしの `validate` はDevConcordのSkillソースを検証します。決定的な検証で確認できるのは構造・メタデータ・参照・ファイル状態です。対象エージェントでのSkill発見、選択、適用は[統合シナリオ](../tests/integration/README.md)に従って個別に評価します。

異常状態の診断や手動復旧ではmanifestとtransaction journalを保持し、内容を確認せず削除しないでください。`recover` が不整合を報告した場合は自動修復を繰り返さず、対象・manifest・transaction backupを保全して調査します。

Claude Code・Codex・Copilotでの実際の発見・呼び出し動作は各エージェントと環境のバージョンに依存します。ローカルユーザースコープの記載はCopilot CLI、Codex CLI/IDE、Claude Codeのそれぞれに対するもので、GitHub-hosted/cloud agentにユーザーのローカルSkillsや `source_root` が見えることを意味しません。静的検証や配布テストは実エージェントによる実行確認の代替ではありません。未実行のエージェントは未検証として報告してください。探索先・仕様は[Agent Skills specification](https://agentskills.io/specification)、[Claude Code Skills](https://code.claude.com/docs/en/skills)、[OpenAI Codex Skills](https://developers.openai.com/codex/skills)、[GitHub Copilot Skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills)を参照してください。

## Skills非対応環境で手動利用

以前の汎用プロンプトを使っていた場合も、該当するSkillの `SKILL.md` とタスクに必要な `references/` の全文を読み、対象エージェントへ渡します。AGENTS/REVIEW生成では依頼内容に応じたreferenceを選びます。Skillの本文だけ、あるいは共通ガイドだけで必要な詳細手順を読んだことにしないでください。ローカル共通資料が必要な場合は、該当Skillの `DevConcord References` セクションにある共通Skill利用または直接CLI手順を使います。
