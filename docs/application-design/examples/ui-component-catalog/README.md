# UIコンポーネントカタログの記載例

[UI Component Catalog](../../ui-component-catalog.md)の例。仮想的なデスクトップアプリの設計・モック段階を想定する。実装済み部品や機能テストの証拠ではない。

## 一覧

| ID | 部品 | 目的 | 使用条件・代替 |
|---|---|---|---|
| `action.button` | Button | 明示的な操作 | Primaryは各タスクの主操作、Secondaryは補助。設定の即時切替はSwitch |
| `setting.switch` | Switch | 二値設定の即時切替 | 複数選択はCheckbox、保存で反映する場合は反映時点を明示 |
| `field.text` | TextInput | 文字入力 | 選択肢が既知ならSelect等を検討 |
| `setting.row` | SettingRow | 設定の名称・説明・値・反映を整理 | SwitchやTextInputを合成。状態所有者は上位の設定モデル |

## 外観・状態の比較

![ボタンのPrimary、Secondary、Disabled、Loadingと、Switchの有効・無効、入力エラーを明暗テーマで比較する例](component-states.svg)

上図は静的な外観例。実際の操作やアクセシビリティ、テーマの実装品質を保証しない。

[HTML/CSS操作ギャラリー](component-gallery.html)は、ローカルに取得してブラウザーで開く。実際の保存・通信・設定変更は行わず、標準コントロールによる入力・フォーカス・トグルを試す。GitHubのHTMLソース表示はブラウザー上での動作確認と異なる。

## 代表契約

| 項目 | Button | Switch |
|---|---|---|
| Variant | Primary、Secondary、Destructive（必要時） | ON / OFF |
| 状態 | 通常、フォーカス、押下、無効、処理中 | 通常、フォーカス、無効、反映失敗 |
| 操作 | Enter / Space、マウス、必要な入力方式 | Space、マウス。切替後の状態を伝える |
| 所有者 | 上位タスクが処理中・結果・取消を管理 | 上位設定モデルが実効値を管理 |
| 失敗時 | タスク側でエラーと再試行を提供 | 実効値へ復元し、失敗を明示 |
| 正本 | 製品の部品実装・契約・意味トークンを参照 | 同左 |
| 現在の段階 | 設計例（未実装） | 設計例（未実装） |

製品では利用箇所、正確な実装シンボル・テスト参照、対応テーマ・言語を適用範囲に応じ追加する。
