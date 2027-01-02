# Non-Intrusive Testing（非干渉型テスト）

AIエージェントは、開発・検証の証拠を維持しながら、並行して作業する利用者の操作環境を奪わない。テストの対象は製品であり、作業中の利用者のデスクトップではない。専用の開発環境まで一律に操作制限を課すものではない。ホストの `shared` / `dedicated` は、利用者と共有する表示・入力環境への操作方針である。検証専用の独立したHeadlessブラウザーや仮想ディスプレイ内の操作は、どちらのモードでも既存の検証権限の範囲で自由に行える。

実験用依存の導入・権限・ホストの資源や設定変更は [Isolated Experimentation](isolated-experimentation.md) に従います。GUIの表示・入力の隔離とは独立した境界であり、専用GUI環境の指定だけでホストの特権を許可するものではありません。

## 環境の選択

起動・操作の前に、コマンドの実行ホストだけでなく実際に表示・入力が到達するデスクトップ、セッション、仮想ディスプレイを確認する。

| モード | 適用条件 | GUI操作の方針 |
|---|---|---|
| `shared`（共有作業環境・既定） | 利用者が同じ表示・入力環境を使用する、または利用形態が不明 | 前面化、フォーカス移動、実マウス・キーボード、デスクトップ切替、共有クリップボードへの書き込み等で他の作業を妨げない。分離環境または非干渉の検証手段を優先する。検証専用のHeadlessブラウザー（Chrome / Edge等）やXvfb等の独立した表示・入力環境内では自由にGUI操作できる |
| `dedicated`（専用開発環境） | 利用者または管理者が、対象の表示・入力環境をAI開発用に専用利用できると明示した | 既存の作業権限の範囲で、フォーカス移動、前面化、マウス・キーボード、スクリーンショット等を自由に利用してよい。他端末・セッションへは許可を拡張しない |

所有者の明示指示、信頼できるホスト/セッションの設定、現在のデスクトップの実態を照合する。構成が不明・矛盾する場合や、専用環境が共有状態に戻った場合は `shared` とする。確認済みのホスト間で非優先側にGUI設定がない場合のみ、所有者の明示的な `force_cross_priority` の適用を認める。エージェント自身が都合よく `dedicated` に変更してはならない。ユーザーが一時的に共有環境で前面操作を許可した場合は指定した対象・時間・操作に限り、終了後は既定方針に戻る。無人・リモート・CI・WSLであることや、単にアイドル状態であることを専用環境の証明にしない。

## 環境ごとの指定

ホストのユーザー設定 `~/.devconcord/config.json` を正本とする。Windowsでは `%USERPROFILE%\.devconcord\config.json`、Linux/WSLではそれぞれのユーザーホームに置く。既存のsource登録と統合し、共有リポジトリや導入先の設定・manifestへコピーしない。旧schema 1（sourceのみ）はそのまま読み込め、GUI設定は未指定として扱う。

schema 2 の例（`source_root` は既存の登録済み絶対パス。GUI設定だけで利用するなら省略可）：

```json
{
  "schema_version": 2,
  "source_root": "/absolute/path/to/DevConcord",
  "gui_testing": {
    "mode": "shared",
    "cross_host_priority": "agent_host",
    "force_cross_priority": false
  }
}
```

| 項目 | 値・既定 | 意味 |
|---|---|---|
| `mode` | `shared`（既定） / `dedicated` | 所有者が指定する当該ホストのGUI検証方針 |
| `cross_host_priority` | `agent_host`（既定） / `display_host` | 実行ホストと表示先ホストが異なる場合の優先側。エージェント動作環境側で指定する |
| `force_cross_priority` | `false`（既定） / `true` | 優先側に明示された設定を、非優先側にGUI設定がない確認済みのホスト間にも適用する。優先側自体が未設定、相手側が明示的に共有、設定が不正、表示先不明の場合は許可を拡張しない |

未設定・未知値は `shared`。旧環境変数 `DEVCONCORD_GUI_TEST_MODE` は廃止方向とし、新しい判定では権限の宣言に使用しない。管理者が旧方式で専用指定していた場合も、設定ファイルへの明示移行を行う。リポジトリのファイルやエージェント自身が設定値を緩和してはならない。

### WSLからWindowsのGUIを操作する場合

WSL上のエージェントからWindowsネイティブアプリを起動する場合や、WSLgを介してWindowsへ表示する場合、エージェント動作環境はWSL、表示/入力先はWindowsである。優先方針はエージェント動作環境の設定から選ぶ。両環境が明示的に `dedicated` なら優先側の設定を採用し、どちらかが明示的に `shared` なら共有扱いとする。

| エージェント側設定 | 表示先側設定 | 優先 / force | 実効モード |
|---|---|---|---|
| `dedicated` | `dedicated` | `agent_host` / false | `dedicated`（エージェント側） |
| `dedicated` | `dedicated` | `display_host` / false | `dedicated`（表示先側） |
| `dedicated` | GUI設定なし | `agent_host` / false | `shared` |
| `dedicated` | GUI設定なし | `agent_host` / true | `dedicated`（特定済みの表示先のみ） |
| `dedicated` | GUI設定なし | `display_host` / true | `shared`（優先側未設定） |
| `dedicated` | 明示的な `shared` | いずれ / true | `shared` |
| `dedicated` | 読取不能・不正・表示先不明 | いずれ / true | `shared` |

したがって、**所有者がWindows側もAI専用であることを確認したPCでは、WSL側だけに `mode: "dedicated"`、`cross_host_priority: "agent_host"`、`force_cross_priority: true` を指定できる**。Windows側設定ファイルの配置は不要。明示的な共有指定や実際に利用者が使用中であること、ホストの制限・ユーザーの明示的な指示は強制指定より優先される。異なる遠隔PC・セッションや不明な表示先をこの指定だけで専用とみなさない。

### 設定・実効値確認

所有者または管理者が実際の利用形態を確認した上で指定する。設定コマンドは既存source登録を保存し、schema 2に更新する。GUI設定だけのファイルから後で `config set-source` を実行してもGUI設定は保持される。

通常の共有PC：

```sh
python3 scripts/manage_skills.py config set-gui-testing --mode shared \
  --cross-host-priority agent_host --no-force-cross-priority
```

Windows側を含めたAI専用開発PCで、WSLの設定を優先する場合（所有者専用の操作）：

```sh
python3 scripts/manage_skills.py config set-gui-testing --mode dedicated \
  --cross-host-priority agent_host --force-cross-priority
```

状態を確認する読み取り専用コマンド（作業中のプロジェクトではなく、実際のDevConcord checkoutのスクリプトを使用する）：

```sh
python3 scripts/manage_skills.py config show
python3 scripts/manage_skills.py config gui-effective --display-host windows
```

`gui-effective` は対象の実際の表示/入力先を明示して呼ぶ。Headlessブラウザーのように利用者の表示・入力環境から分離されていることを確認した場合、その操作を行うために `dedicated` への変更や追加設定は不要である。エージェント側の表示先は `agent`（例：独立Xvfb）、Windowsネイティブ・WSLgは `windows`、特定できなければ `unknown`。Windows上の `windows` は同一ホスト。WSLからはWindowsのユーザープロファイルを非GUIのOSコマンドで取得して設定を読み取り、プロファイルを特定できない場合は共有扱いとする。設定がなくても `gui-effective` は共有の判定と理由を出す。CLIが利用できない場合も不明な専用許可を推測しない。WSL以外の未知のホスト間接続は共有扱いとし、確認済みの分離検証を進める。

上記はOSの入力制御やDevConcordによる強制隔離を実装するコマンドではない。設定の正本を編集するのは所有者・管理者のみであり、エージェントは読み取りと実効値の確認を行う。環境・設定・利用者の明示的な制限を照合し、対象環境が変わった場合は再判定する。設定ファイルの破損・不明なスキーマは自動修復せず、共有扱いで安全な検証を継続する。

## 検証方法の選択

必要な証拠と影響先に応じて、次の候補から選ぶ。単にテストを省くことや製品そのもののフォーカス挙動を変えることを解決策にしない。

| 対象 | 主な候補 | 確認上の限界 |
|---|---|---|
| Web UI（Windows / Linux / WSL等） | Headlessブラウザー（Chrome / EdgeまたはPlaywrightのChromium等）＋Playwright等を第一選択として強く推奨。実アプリ、独立したテスト用プロファイル、実画像キャプチャ | 実OSのネイティブウィンドウや実IME、対象ブラウザー・WebView2固有の挙動を自動的には証明しない |
| Linux GUI / WSL | X11対応のアプリはXvfbを第一選択として強く推奨する。Wayland専用なら分離した仮想コンポジター、必要に応じてオフスクリーン描画 | WSLg経由の通常表示は共有Windowsに届く。ソフトウェア描画や仮想入力は実GPU・標準IMEの証明と区別する |
| WindowsネイティブGUI | テスト専用のWindows仮想デスクトップを優先し、非アクティブ起動、対象コントロールへのUI Automationと組み合わせる。独立した入力が必要なら専用Windows VM・テストPC・分離セッション | 仮想デスクトップは表示上のワークスペースであり、入力隔離を保証しない。非アクティブ起動も後続ダイアログ等を保証しない。UI Automationの対応は実装依存 |
| 実入力・OSフォーカス・IME・DPI・実GPU・マルチウィンドウ | 対象プラットフォームに合う専用環境、または利用者が明示的に許可した共有環境での限定検証 | ヘッドレスで同等とできない証拠を、代理テストの成功で埋めない |

実アプリを起動した画面を確認する標準は、[Runtime Visual Verification](../application-design/ui-ux-guide.md#sec15-runtime-visual-verification)のとおり維持する。安全な代替手段で必要な観察ができなければ、その部分だけの未検証・理由・必要な環境/操作を示し、共有環境での前面操作が不可避な場合は事前に許可を得る。許可待ちでも独立して安全に行えるテストは進める。

### Web UI：Headlessブラウザーを第一選択とする

Windows・Linux・WSL等では、Web UIの動作・視覚検証にHeadless Chrome / Edge（またはPlaywrightのChromium等）を第一選択として強く推奨する。ブラウザーの画面を利用者のデスクトップに表示せず、操作をブラウザーのAPIに限定し、テスト用プロファイルとコンテキストを分離できるなら、`shared` / `dedicated` にかかわらず**隔離されたHeadlessブラウザー内のGUI操作を個別許可なしで自由に行える**。WindowsのWeb UIでも仮想デスクトップは不要であり、Linux/WSLのWeb UIでも通常はXvfbを必要としない。ホストのモードは変更しない。

- 実際のアプリを起動し、Playwright等で画面遷移、クリック、キーボード入力、フォーム操作、レスポンシブレイアウトや表示状態を確認する。ページ内の入力・フォーカスとOS全体の入力・フォーカスを区別する。実画像キャプチャは実際に視認・評価し、DOMの確認やキャプチャ生成だけで視覚検証済みとしない。
- テスト専用のブラウザープロセス/一時プロファイル（必要なら明示したテスト用user-data-dir）・ブラウザーコンテキスト・データを使用し、利用者の通常プロファイル、既存ブラウザーや遠隔デバッグセッションに接続しない。外部アプリ起動、OS固有ダイアログ、ダウンロード先、共有クリップボード、実サービスへの副作用を確認し、隔離されない操作は別途扱う。プロファイルやHeadlessモード自体をホスト全体のセキュリティサンドボックスとみなさない。
- Playwrightの付属Chromiumは汎用的な検証候補、Chrome / Edgeの配布版固有の挙動が必要なら利用可能な対象ブラウザーのチャンネルを選ぶ。Headlessの実装や対象ブラウザーの版・OS・ビューポート・倍率・言語・テーマ等を確認する。対象がFirefox / WebKit等であれば対応する実ブラウザーを用いる。依存の導入・更新は既存の承認と環境変更の方針に従う。
- Headlessが利用できない、起動が失敗した、または分離を確認できない場合、共有デスクトップへの自動フォールバックは禁止する。検証対象に適した仮想ディスプレイ、分離セッション、専用環境等を選び、共有環境で不可避な前面操作には事前許可を得る。テストで起動したプロセス・コンテキスト・一時データのみを後片付けする。
- Headlessブラウザーの成功をネイティブGUI、WebView2ホスト統合、実IME、OS固有フォーカス・アクセシビリティ・DPI・GPU、ブラウザーの拡張/シェル等の実証に流用しない。実際の対象環境に対する追加検証が必要な場合は、確認済みの隔離環境や許可された操作で行い、未確認項目を明示する。

PlaywrightでWindows上のMicrosoft Edgeを使用する最小例（Chromeを対象にする場合は `channel: 'chrome'`）。インストール済みの対象ブラウザーで、実アプリのURL・操作・期待結果に置き換える。

```javascript
import { chromium } from 'playwright';

const browser = await chromium.launch({ channel: 'msedge', headless: true });
try {
  const context = await browser.newContext();
  const page = await context.newPage();
  await page.goto('http://127.0.0.1:3000');
  await page.screenshot({ path: 'test-screen.png' });
} finally {
  await browser.close();
}
```

画像ファイルはテスト用の出力先に保存し、秘密情報を含まないことを確認して実際に視認する。この例自体は製品の操作・合格判定を代替しない。

### Linux / WSL：Xvfbを第一選択とする

共有・不明なホストでも、テスト専用のXvfb内に表示・入力・キャプチャが閉じていることを確認できれば、委任された検証の範囲で**その仮想ディスプレイ内のフォーカス移動、マウス・キーボード操作、ウィンドウ移動、ダイアログ操作を個別許可なしで自由に行える**。ホスト自体の `shared` は変更せず、利用者の物理デスクトップ・入力・共有クリップボードへの操作権限は増えない。これは `dedicated` の自己認定ではなく、分離境界内の通常の検証である。Xvfbは表示・入力の分離手段であり、ファイル、ネットワーク、音声、ホスト全体を隔離するセキュリティサンドボックスではない。

- X11対応のGUIは、起動前にXvfbと必要な依存（例：`xauth`）の利用可否を確認し、原則としてXvfbで検証する。テストごとの独立したディスプレイ番号と認証を使用し、TCP接続を無効にする。
- アプリと操作・キャプチャツールの `DISPLAY` と実際の描画バックエンドを照合する。WSLgのWayland/X11や物理表示、単一インスタンスの既存アプリ、外部ブラウザー等へ処理が流れないよう、テスト用プロファイル・データ・必要なプロセス境界を分離する。
- Waylandの環境変数を外すだけではX11使用の保証にならない。対象のGUIフレームワークが提供するX11選択方法を必要に応じて用い、実際の表示先を確認する。Wayland専用のアプリは独立したヘッドレスコンポジターを検討する。
- 入力は対象のXサーバーに限定したツールで行い、キャプチャもそのディスプレイから取得する。ウィンドウマネージャーが必要な操作では同じ仮想ディスプレイ内に起動する。GPU・IME・DPI・実OSのフォーカス挙動などXvfbで再現できない条件は別途検証する。
- Xvfbが利用できない、または隔離・バックエンドを確認できない場合、共有デスクトップへの自動フォールバックは禁止する。既存の安全な代替手段を選び、依存の追加は既存の承認・環境変更ルールに従う。

X11対応アプリをテスト専用の実行コマンドで起動する例（操作・キャプチャまで含めた実際のテスト用スクリプトに置き換える）：

```sh
env -u WAYLAND_DISPLAY -u WAYLAND_SOCKET \
  xvfb-run -a -s "-screen 0 1920x1080x24 -nolisten tcp" ./gui-test
```

`xvfb-run` 配下のプロセスには独立した `DISPLAY` が渡る。画面サイズは検証条件に合わせ、起動したテスト用プロセスのみを後片付けする。実行例はホストの設定変更や依存インストールの指示ではない。

### Windows：テスト専用の仮想デスクトップを優先する

WindowsネイティブGUIでは、既存のテスト専用仮想デスクトップを使用できる場合は優先する。Windows標準の仮想デスクトップはXvfbに相当する独立した入力サーバーではない。利用者が別のデスクトップで作業中でも、前面化・デスクトップ切替・グローバル入力・共有クリップボードへの操作は許可なしに行わない。

- テスト用デスクトップ、非アクティブな起動・配置、表示先を確認する。起動時に一瞬でも利用者側に前面表示してから移動する方法を非干渉とはみなさない。
- テスト対象ウィンドウを限定したAPIやUI Automation、対象画面のキャプチャを用いる。別デスクトップ上であっても実行APIによっては前面移動が必要であり、描画や入力が正しく機能するとは限らない。新規ダイアログ・子ウィンドウも確認する。
- Windowsの公開API `IVirtualDesktopManager` はウィンドウの所属確認・移動に利用できるが、任意の仮想デスクトップの作成・切替・独立入力を提供するAPIではない。事前に構成された環境や検証済みの手段を再利用し、利用者の作業デスクトップを勝手に作成・切替・移動しない。
- 独立した実入力・前面操作が必要なら、確認済みの分離セッション、専用VMまたは専用PCを選ぶ。安全な方法で実操作を行えない共有環境では、必要な部分だけ事前許可を得る。WSLから起動するWindowsバイナリにもこの規則を適用する。

## 実行時の境界

- 起動する実行ファイル、対象ウィンドウ・セッション、子プロセスと副作用を特定する。テスト用プロファイル・入力・一時データを使用し、利用者のアプリや実データを操作しない。
- 共有環境では、利用者と共有するデスクトップの座標クリックやグローバルキー送信、フォーカスを奪う操作、共有クリップボード変更を既定で行わない。テストウィンドウに対象を限定したAPIを使う場合も、前面化、副作用、誤送信がないことを確認する。フォーカスを事後に戻すだけの方式を非干渉とみなさない。
- 同じ入力環境を複数エージェントが使う場合は、前面操作を同時実行せず、セッションを分離するか排他的に使用する。専用環境でも別エージェントの進行中操作は妨げない。
- 起動したアプリ・ブラウザー・補助プロセスを必要な範囲で後片付けし、利用者が起動したプロセスを終了しない。意図しない前面化・入力・デスクトップ切替を検知したらその操作を止め、安全な方法へ切り替える。勝手なフォーカス復元や入力再送により別アプリを操作しない。
- 観測した画面、対象環境とモード、実行した操作、結果、未検証項目を既存のテスト・レビュー・PRで簡潔に示す。秘密や利用者のデスクトップ画像を収集・保存しない。別の台帳やスコアを追加しない。

## 参考資料

- [Chrome for Developers: Chrome Headless mode](https://developer.chrome.com/docs/automation-and-testing/headless)
- [Playwright: Browsers（Chrome / EdgeとHeadless）](https://playwright.dev/docs/browsers)
- [Playwright: Browser context isolation](https://playwright.dev/docs/browser-contexts)
- [Microsoft: PlaywrightとEdge](https://learn.microsoft.com/en-us/microsoft-edge/playwright/)
- [Microsoft: PlaywrightとWebView2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/playwright)
- [Microsoft: STARTUPINFOとウィンドウ初期表示](https://learn.microsoft.com/en-us/windows/win32/procthread/setting-window-properties-using-startupinfo)
- [Microsoft: ShowWindow](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-showwindow)
- [Microsoft: レンダリング/入力デスクトップ](https://learn.microsoft.com/en-us/windows/desktop/winstation/desktops)
- [Microsoft: WSLg](https://github.com/microsoft/wslg)
- [X.Org: Xvfb](https://www.x.org/X11R6/)
- [Debian: xvfb-run](https://manpages.debian.org/bookworm/xvfb/xvfb-run.1.en.html)
- [Microsoft: Windowsの複数デスクトップ](https://support.microsoft.com/en-us/windows/experience/configure-multiple-desktops-in-windows)
- [Microsoft: IVirtualDesktopManager](https://learn.microsoft.com/windows/win32/api/shobjidl_core/nn-shobjidl_core-ivirtualdesktopmanager)
