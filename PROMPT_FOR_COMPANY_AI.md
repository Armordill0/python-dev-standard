# 会社のAI（Kilo Code / Claude Code / Cline / Antigravity）に貼るプロンプト

既存のプロジェクトで以下をそのままチャット欄に貼り付けると、不足ファイル・ルール・品質ゲート・CI を安全に差分整備してくれます。（会社環境で外部フォルダをダウンロードできない場合は、`COMPANY_PYTHON_ENV_GUIDE.md` のテキスト全文もあわせて貼り付けるか参照させてください。）

````markdown
既存の Python（および Web フロント併用）開発環境を、チーム標準の「PEP 8 小文字 7フォルダ構成・低トークン・高再現性・英語 PEP 8 規約・自動品質ゲート/CI」へアップデートしてください。
既存の業務ロジックや動作は壊さず、以下の仕様に沿って差分を確認しながら段階的に整備してください。
（注：既存社内リポジトリのパス制約によりルートフォルダ名 `Scripts/`, `Docs/`, `Settings/`, `Tests/`, `Data/` をすぐ改名できない場合は、フォルダ名を無理に変更せず、中身・規約・品質チェック・CI だけを現行パスに合わせて適用し、変更点を報告してください。）

### 1. 正本ルーターと 3 ツール橋渡しファイル
- ルールの正本はリポジトリ直下の `AGENTS.md` に一本化する（Progressive Disclosure 型・On-Demand Task Routing Table・Verify ワンライナー付き）。
- ルール本文を重複させず、以下 3 つの最小橋渡しファイルを作成する：
  1. Claude Code 用：`CLAUDE.md`
  2. Cline 用：`.clinerules`
  3. Kilo Code 用：`.kilocode/rules/guidelines.md`

### 2. PEP 8 小文字 7フォルダ標準（新規／移行可能環境）
- ルート直下を `backend/`（`core/`, `app/`）・`data/`（`.gitkeep`）・`docs/`（`for_ai/`, `for_developers/`）・`frontend/`（`.gitkeep`、`web/` ほか）・`scripts/`・`settings/`・`tests/` に整理し、`.github/`, `.vscode/`, `.gitignore`, `.gitattributes`, `AGENTS.md`, `pytest.ini` を配置する。
- 依存方向は単方向のみ：`backend/main.py` -> `backend/app/` -> `backend/core/`（および `frontend/web/js/main.js` -> `app/` -> `core/`）。Core は絶対に App を import しない。
- `data/.gitkeep` と `frontend/.gitkeep` を保持し、`.gitignore` / `.dockerignore` では `/data/` のように先頭 `/` アンカーを付け、`backend/data/` 等を誤除外しない。

### 3. コーディング規約（社内ルール＋AI トークン最適化統合版）
- **言語規約**: コード内のコメント・docstring（`Args / Returns / Raises`）・ログ出力・`docs/for_ai/**`・`tests/README.md`・コミットメッセージは **英語 + 半角 `()`** で統一する（Excel 列名・DB カラム・JSON キー等の外部定義名はそのまま保持）。`docs/for_developers/**` とチャット応答は日本語。
- **ファイル行数とモジュールインデックス**: 1 ファイル目安 300〜500 行（上限 500 行）。`docs/for_ai/MODULE_INDEX.md` に全モジュールと責務の対応表を置き、AI が全ファイル検索せず対象だけを特定できるようにする。
- **コンパクトヘッダ & インポート順**: 新規・修正する `.py` ファイル先頭には簡潔な英語ヘッダ（`Name`, `Description`, `Requires`, `Remarks`, `Version: vX.Y.Z (yyyy/mm/dd) [@editor] summary`、1 日 1 行）を付け、インポートは `# Standard library` -> `# Third-party` -> `# Core` -> `# App` に分類する。
- **PEP 8 & 信頼性**: 4 スペースインデント、型アノテーション、`typing.Final` / dataclass による定数管理、裸の `except:` / `except ...: pass` 禁止、`open(..., encoding="utf-8")`、一時ファイル + `os.replace()` による原子的書き込み、全外部通信への明示的 `timeout`、`with` / `try...finally` を徹底する。
- **Web / Cloud 構成を含む場合**: 環境変数は `backend/core/core_env.py` で `.strip()` 読込し、本番は fail-closed（長いシークレット必須・`dev-login` 無効・トレースバック非露出）、モバイル対応は `viewport-fit=cover`・入力 `16px`・縦長固定ナビ親への `backdrop-filter` 禁止・`modulepreload` と内部 `import` の URL 一致（`?v=` 混在禁止）を守る。

### 4. 低コスト品質ゲート・テスト・CI（`.github/workflows/test.yml`）
- `scripts/check_quality.py`（500 行上限、i18n JSON キー整合、シークレット検知、ignore アンカー、旧大文字パス検知、`MODULE_INDEX.md` 同期）を導入または更新する。
- `tests/README.md` に `smoke`（`python -B -m compileall -q backend scripts tests; python -B scripts/check_quality.py`）と `full`（`python -B -m pytest`）の実行手順、単体テスト（`tests/blackbox/test_*.py`）・結合テスト（`tests/integration/test_*.py`）基準を集約する。
- GitHub Actions（`.github/workflows/test.yml`）でヘッドレス Linux 環境上で `compileall`、`check_quality.py`、`pytest`（Web フロントがある場合は `node --check` や `npm test`）が通るようにする。

### 5. 作業手順
1. 現在の構成・既存 `AGENTS.md`・テスト環境を確認し、変更方針と対象ファイル一覧を提示する。
2. 既存ロジックを壊さずにひな型ファイル・規約・品質チェック・CI を整備する（必要に応じて長大ファイルの分割候補を提案する）。
3. `python -B -m compileall`・品質チェック・`pytest` を実行し、変更一覧・検証結果・未対応事項を日本語で報告する。
````
