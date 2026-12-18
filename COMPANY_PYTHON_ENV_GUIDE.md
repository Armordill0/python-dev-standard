# 会社環境向け Python チーム開発標準 再現ガイド（1ファイル完結・全文テキスト版）

> ### 👤 使い方（ZIP ダウンロード不可の会社環境向け）
> このファイル **1 枚だけ**（または `PROMPT_FOR_COMPANY_AI.md` と併用）に、4階層設計・PEP 8 小文字 7フォルダ構成・英語 PEP 8 コーディング規約・全テンプレートファイル・品質ゲートスクリプト（`core_env.py` / `check_quality.py`）の **テキスト全文** を収録しています。
> VSCode の AI 拡張（Kilo Code / Claude Code / Cline / Antigravity）のチャット欄へ貼り付け、次のように指示してください：
>
> **「`COMPANY_PYTHON_ENV_GUIDE.md` の内容に従って、このプロジェクトのフォルダ構成・ルール・ドキュメント・品質ゲート・CI を整備してください（既存業務ロジックは壊さないこと）。」**

---

## 1. 全体アーキテクチャ（4階層分離 & レガシー互換）

### 4階層モデル
- **L1（Runtime / Container）**: Windows スタンドアロン向けランタイム（`.embeddablepython/`）または Linux コンテナ基盤（Docker / Python 3.12+ `.venv`）
- **L2（Shared Base）**: L3 共通の PEP 8 小文字 7フォルダ規約、`AGENTS.md` ルーティング型、品質ゲート（`scripts/check_quality.py`）、環境変数安全読込（`backend/core/core_env.py`）
- **L3（Profile Core）**:
  - **Local Windows Core**: 起動バッチ、自動更新（ステージング検証）、`callback_logger`、`--show_error_dialog false`
  - **Cloud Web Core**: FastAPI + Cloud Run + Firestore/SQLite 抽象化 + Google OAuth 2.0 + Vanilla ES Modules（ビルド不要・モバイル対応）
- **L4（App / Tool）**: 各業務ツール・Web アプリ固有処理（`backend/app/`, `frontend/web/js/app/`）

### レガシー構成からの変換マッピング（社内既存環境向け）
既存社内リポジトリの命名制約で即座に改名できない場合は、フォルダ名のみ現行のまま維持し、中身（ルール・ヘッダ・`MODULE_INDEX.md`・`check_quality.py`・CI）を段階適用できます。

| 旧名称（PascalCase 4/5フォルダ） | 新標準（PEP 8 小文字 7フォルダ） | 役割 |
| :--- | :--- | :--- |
| `Scripts/` / `src/` | `backend/` | `main.py`, `core/`, `app/`（Web 以外のバックエンド・ロジック） |
| `Scripts/User/` / `src/user/` | `backend/app/` | ツール・アプリ固有ロジック（Core からの逆参照禁止） |
| `Scripts/Core/` / `src/core/` | `backend/core/` | 全ツール共通基盤 |
| （新規・外出し） | `frontend/` | `.gitkeep` 必須。Web は `frontend/web/`（予約: `desktop/`, `mobile/`, `shared/`） |
| （補助・デプロイ・品質） | `scripts/` | `check_quality.py`, `sync_core.py`, dev/deploy スクリプト |
| `Settings/` / `config/` | `settings/` | `requirements.txt`, `app_setting.sample.json`, `core/`, Terraform 等 |
| `Data/` | `data/` | `.gitkeep` のみ Git 管理（`.gitignore` / `.dockerignore` で `/data/` アンカー必須） |
| `Docs/` | `docs/` | `for_ai/`（英語・低トークン）, `for_developers/`（日本語） |
| `Tests/` | `tests/` | `README.md`, `blackbox/`, `integration/` |

---

## 2. PEP 8 小文字 7フォルダ 標準ツリー

```text
<ProjectRoot>/
├── AGENTS.md                        # 条件付き目次型ルーター（AIルールの正本）
├── CLAUDE.md                        # Claude Code 用最小橋渡し
├── .clinerules                      # Cline 用最小橋渡し
├── .kilocode/rules/guidelines.md    # Kilo Code 用最小橋渡し
├── .github/workflows/test.yml       # ヘッドレス自動テスト & 品質ゲート CI
├── .gitattributes                   # 改行コード固定（CRLF/LF事故防止）
├── .gitignore                       # アンカー付きデータ・シークレット除外
├── pytest.ini                       # ルート直下での pytest 設定
├── backend/
│   ├── __init__.py
│   ├── main.py                      # 薄いエントリポイント（ASGI または CLI ランチャ）
│   ├── core/
│   │   ├── __init__.py
│   │   └── core_env.py              # .strip() 付き環境変数リーダ（L2/L3 共通）
│   └── app/                         # ツール/アプリ固有処理（Core から import 禁止）
│       └── .gitkeep
├── frontend/
│   ├── .gitkeep                     # API 専用・CLI ツールでも空フォルダ＋.gitkeep を保持
│   └── web/                         # Web UI がある場合（index.html, css/, js/{core,app}/, i18n/）
├── data/                            # 実行時出力・DB・ログ（.gitkeep のみ Git 管理）
│   ├── log/.gitkeep
│   ├── save/.gitkeep
│   └── temp/.gitkeep
├── docs/
│   ├── README.md                    # 全ドキュメント目次
│   └── for_ai/                      # AI向け（英語・低トークン）
│       ├── README.md
│       ├── MODULE_INDEX.md          # 全モジュール責務一覧（grep 削減・CI 同期検証）
│       ├── rules/coding_rules.md    # 規約・信頼性・セキュリティルール
│       ├── project/
│       │   ├── PROJECT_STATUS.md    # 必須8項目の進捗・意思決定資料
│       │   ├── concept/.gitkeep
│       │   └── references/.gitkeep
│       ├── core/                    # backend/core/ 仕様書
│       └── app/                     # backend/app/ 仕様書
│   └── for_developers/              # 人間向けガイド（日本語）
├── scripts/
│   └── check_quality.py             # 500行上限・i18n・機密・アンカー・index 自動検証
├── settings/
│   ├── requirements.txt             # pip ライブラリ一覧（バージョン固定、pytest含む）
│   └── app_setting.sample.json      # 設定ひな型（Git管理。実設定は Git 除外）
└── tests/
    ├── README.md                    # 低トークンテスト一覧・結合テスト設計基準
    ├── blackbox/                    # スクリプト/モジュール単体テスト（test_<module>.py）
    └── integration/                 # 結合テスト（test_<feature>.py）
```

---

## 3. 社内コーディングルール＋AI 最適化 統合判断表

| ルール項目 | 本標準の採用方針 | 理由 |
| :--- | :--- | :--- |
| コメント・docstring・ログ | **英語 + 半角 `()` で統一** | 個人グローバル規約と英語圏 AI モデルの精度・トークン効率に統一（外部 JSON/DB/Excel キー名はそのまま保持） |
| ファイルヘッダ & Version | **コンパクト英語ヘッダ採用** | `Name / Description / Requires / Remarks / Version: vX.Y.Z (yyyy/mm/dd) [@editor] summary`（1 日 1 行）。長大な `###` 装飾バナーは削除しトークン削減 |
| インポート分類 | **4区分英語コメント採用** | `# Standard library` → `# Third-party` → `# Core` → `# App` |
| 整形・行数制限 | **標準 4スペース PEP 8 / 上限 500行** | 全角 `（）`・縦揃え・3行空行は 500行上限（`check_quality.py`）と競合するため標準 PEP 8 を採用 |
| 定数・エラー・文字コード | **採用** | `typing.Final` / dataclass、裸の `except:`・`except: pass` 禁止、`open(..., encoding="utf-8")`、一時ファイル + `os.replace()`、明示的 `timeout` |
| バージョン管理・検証 | **Git ブランチ + `python -B`** | 外部フォルダコピーではなくトピックブランチ + PR で保全し、`compileall` / `pytest` は `-B` でキャッシュ生成を抑制 |
| Local vs Cloud Web 分岐 | **プロファイル別ルール併記** | Local は `callback_logger` + `--show_error_dialog false`、Web は `logging.getLogger(__name__)` + fail-closed 本番検証 |

---

## 4. エージェントルール正本＆橋渡し（全文）

### `AGENTS.md`
```markdown
# AGENTS.md — Python Local & Cloud Web Workspace Router

> **Progressive Disclosure Rule**: Do NOT read all documentation upfront. Read ONLY the specific file listed below for your current task. Detailed rules live in `docs/for_ai/rules/coding_rules.md`.

## 1. Core Invariants
- **4-Tier Architecture**: `L1 (Runtime / Docker)` -> `L2 (Shared Base)` -> `L3 (Local Windows or Cloud Web)` -> `L4 (Individual Tool / App)`.
- **PEP 8 Lowercase 7-Folder Root**: `backend/` (`core/`, `app/`), `data/`, `docs/` (`for_ai/`, `for_developers/`), `frontend/` (retain `.gitkeep`; `web/` + reserved `desktop/`, `mobile/`, `shared/`), `scripts/`, `settings/`, `tests/` + `.github/`, `.vscode/`, `.gitignore`, `.gitattributes`, `AGENTS.md`, `pytest.ini`. Keep `data/.gitkeep` and `frontend/.gitkeep`.
- **Dependency Direction**: `backend/main.py` -> `backend/app/` -> `backend/core/` and `frontend/web/js/main.js` -> `frontend/web/js/app/` -> `frontend/web/js/core/` (Core never imports App).
- **Language & Security**: Chat in natural Japanese; code, commits, `AGENTS.md`, `docs/for_ai/**`, and `tests/README.md` in English; `docs/for_developers/**` in Japanese. Never commit `.env`, real `settings/app_setting.json`, credentials, or private URLs.
- **Runtime Profiles**:
  - **Local Windows**: `.embeddablepython/python.exe`, pass `--show_error_dialog false`, declare pip packages in `settings/requirements.txt`.
  - **Cloud Web (Cloud Run)**: `.venv` locally + Linux Docker container, `FastAPI + Firestore/SQLite + Google OAuth + Vanilla ES Modules`, fail-closed production checks.
- **Verify**: `python -B -m compileall -q backend scripts tests; python -B scripts/check_quality.py; python -B -m pytest`

## 2. On-Demand Task Routing Table
| Current Task | Files to Read On-Demand |
| :--- | :--- |
| **1. Understand goals, architecture, or progress** | `docs/for_ai/project/PROJECT_STATUS.md`, `docs/for_ai/MODULE_INDEX.md`, `docs/README.md` |
| **2. Inspect or modify Python (`backend/`, `scripts/`)** | `docs/for_ai/MODULE_INDEX.md`, Target spec `docs/for_ai/{core,app}/<script>.md`, `docs/for_ai/rules/coding_rules.md`, then target `.py` |
| **3. Inspect or modify Frontend (`frontend/`)** | `docs/for_ai/MODULE_INDEX.md`, `docs/for_ai/rules/coding_rules.md`, then target `frontend/web/{index.html,css/*,js/*,i18n/*}` |
| **4. Run tests, quality gate, or CI** | `tests/README.md`, `scripts/check_quality.py`, `.github/workflows/test.yml` |
| **5. Setup environment, dependencies, or release** | `docs/for_ai/SETUP.md` (and deploy/release scripts under `scripts/` or `backend/core/`) |
```

### `CLAUDE.md`
```markdown
# CLAUDE.md — Claude Code Entry Point

Read and follow `@AGENTS.md` at the repository root as the single canonical router.
Do NOT duplicate rules here or scan all files upfront; follow the On-Demand Task Routing Table in `AGENTS.md` and run the `Verify` command after edits.
```

### `.clinerules`
```markdown
# .clinerules — Cline Entry Point

1. Read `AGENTS.md` at the repository root as the single canonical router.
2. Follow its On-Demand Task Routing Table (`docs/for_ai/MODULE_INDEX.md`, `docs/for_ai/project/PROJECT_STATUS.md`, `docs/for_ai/rules/coding_rules.md`) instead of scanning all source/test files.
3. Run the `Verify` command in `AGENTS.md` after edits.
```

### `.kilocode/rules/guidelines.md`
```markdown
# Kilo Code Guidelines — Entry Point

1. Treat `AGENTS.md` at the repository root as the single canonical router.
2. Follow its On-Demand Task Routing Table (`docs/for_ai/MODULE_INDEX.md`, `docs/for_ai/rules/coding_rules.md`, `tests/README.md`) to minimize token consumption.
3. Run the `Verify` command in `AGENTS.md` after edits.
```

---

## 5. ドキュメント・規約・テストひな型（全文）

### `docs/for_ai/rules/coding_rules.md`
```markdown
# Coding, Reliability & Security Rules (Python Standard)

## 1. Layout & Naming (PEP 8 Lowercase 7-Folder Root)
| Rule | Specification |
| :--- | :--- |
| **Root Structure** | `backend/` (`core/`, `app/`), `data/`, `docs/` (`for_ai/`, `for_developers/`), `frontend/` (retain `.gitkeep`; `web/` + reserved `desktop/`, `mobile/`, `shared/`), `scripts/`, `settings/`, `tests/` + `.github/`, `.vscode/`, `AGENTS.md`, `pytest.ini` |
| **Package vs Module** | Package dirs: lowercase without underscores (`backend`, `core`, `app`). Files: `snake_case.py`. Repo/infra names: `kebab-case`. |
| **Dependency Direction** | Backend: `backend/main.py` -> `backend/app/` -> `backend/core/` only. Frontend: `main.js` -> `app/` -> `core/` only. Core never imports App. |
| **Class Layout (App)** | Prefer 1 feature = 1 file (`backend/app/`); keep every source file within **300-500 lines** (`scripts/check_quality.py` fails above 500). |
| **Language & Comments** | Code identifiers, comments, docstrings (`Args / Returns / Raises`), log messages, and commits MUST be in **English** with standard ASCII `()`. Preserve external JSON/DB/Excel column keys verbatim. |
| **File Header & Version** | Start `.py` modules with a compact EN docstring: `Name`, `Description`, `Requires`, `Remarks`, `Version` (1 line/date: `vX.Y.Z (yyyy/mm/dd) [@editor] summary`). Group imports: `# Standard library` -> `# Third-party` -> `# Core` -> `# App`. |
| **Code Style** | Standard PEP 8 (4-space indent, Python 3.12+ type hints, ES2022 modules without inline `<script>`). Semver: initial `1.0.0`, feature `y+1, z=0`, fix/docs `z+1`. |

## 2. Memory Efficiency, Resource Safety & Security
| Area | Mandatory Rule |
| :--- | :--- |
| **Env Stripping** | Read env vars via `backend/core/core_env.py` (`.strip()` prevents PowerShell pipe newline issues). |
| **Constants & Errors** | Use `typing.Final` or config dataclasses instead of magic numbers. Never use bare `except:` or `except ...: pass`; log and re-raise or fail closed cleanly. |
| **Streaming & Cleanup** | Stream large files/datasets (generators, chunked reads). Wrap files, DB sessions, HTTP clients, and subprocesses in `with` or `try...finally`. Specify `encoding="utf-8"` on `open()`. |
| **Timeouts & Retries** | Every external HTTP/DB/SMTP/SSH/subprocess call MUST set an explicit `timeout` (e.g. `timeout=10.0`). Use bounded retries for transient errors. |
| **Atomic File Writes** | Write state/config files to a temporary file in the same directory and commit via `os.replace()`. |
| **Cross-OS Paths** | Use `pathlib.Path` and lowercase paths everywhere (never hardcode `C:\` or `\`). |
| **Secret Hygiene** | Never commit `.env`, `.db`, `.session_secret`, real `settings/app_setting.json`, or credentials. Anchor `/data/` in `.gitignore`, `.dockerignore`, and `.gcloudignore`. |

## 3. Runtime Profile Rules (Local vs Cloud Web)
- **Local Windows CLI**: Use `.embeddablepython/python.exe` (or `.venv`), pass `--show_error_dialog false`, keep `backend/main.py` logic between `# ここからメイン処理` and `# ここまでメイン処理` when extending legacy company launchers, and route errors via `callback_logger`.
- **Cloud Web (FastAPI / Cloud Run / Mobile Web)**:
  - Use `logging.getLogger(__name__)`; fail closed when `APP_ENV=production` (`SESSION_SECRET` >= 32 chars, disable `dev-login`, hide OpenAPI unless `ENABLE_API_DOCS=true`).
  - Enforce JSON depth/size validation, HTTP body size limits (`413`), split read/write rate limits, gated `X-Forwarded-For` trust (`TRUST_PROXY_HEADERS`), strict `Origin` checks when `PUBLIC_BASE_URL` is set, and cached `user` revocation (`disabled`, `session_version`).
  - Mobile/iOS WebKit: use `viewport-fit=cover`, `font-size: 16px` on inputs, NEVER apply `backdrop-filter` to ancestors of `position: fixed` portrait nav, keep `<link rel="modulepreload">` and internal JS imports unversioned (never mix `?v=` with bare imports), and sync `i18n/ja.json` & `en.json` keys.
```

### `docs/for_ai/MODULE_INDEX.md`
```markdown
# Module Index

> **AI Token Saver**: Read this file FIRST to locate the exact module before opening any `.py`, `.js`, `.ts`, or `.tsx` file. Keep this index updated whenever source files are added, renamed, or removed (`scripts/check_quality.py` enforces sync).

## Core Modules (`backend/core/`)
| File | Responsibility |
| :--- | :--- |
| `backend/core/core_env.py` | Shared environment-variable readers with strict `.strip()` handling |

## Operations & Scripts (`scripts/`)
| File | Responsibility |
| :--- | :--- |
| `scripts/check_quality.py` | Line-limit (<= 500), i18n parity, secret scan, ignore-anchor, legacy-path, and index gate |
```

### `docs/README.md`
```markdown
# Documentation Index

| Category | Path | Language | Purpose |
| :--- | :--- | :---: | :--- |
| **Project Status (8 Required Sections)** | `docs/for_ai/project/PROJECT_STATUS.md` | EN | Objective, current analysis, targets/approach rationale, schedule, progress, and next actions |
| **Module Index (Token Saver)** | `docs/for_ai/MODULE_INDEX.md` | EN | Full module responsibility table (`scripts/check_quality.py` enforces sync) |
| **Concepts & Drafts** | `docs/for_ai/project/concept/` | JA/EN | Early concept notes and rough design drafts |
| **References** | `docs/for_ai/project/references/` | JA/EN | Reference links and external specifications |
| **AI Specifications & Rules** | `docs/for_ai/README.md` | EN | Low-token module specs (`core/`, `app/`) and `rules/coding_rules.md` |
| **Developer Guides** | `docs/for_developers/` | JA | Human-facing explanations, setup, and operational guides |
| **Test Catalog** | `../tests/README.md` | EN | Black-box & integration test cases, `smoke`/`full` commands, and expected results |
```

### `docs/for_ai/README.md`
```markdown
# AI Documentation Index

| File | Purpose |
| :--- | :--- |
| `../README.md` | Master index of all project, AI, developer, and test documentation |
| `MODULE_INDEX.md` | Quick lookup table of every source module (Read BEFORE searching or opening files) |
| `project/PROJECT_STATUS.md` | Mandatory 8-section project tracking document (goals, rationale, schedule, progress) |
| `SETUP.md` | Environment bootstrap, `.venv` / `.embeddablepython/`, and CI/deploy steps |
| `rules/coding_rules.md` | PEP 8 naming, compact headers, dependency direction, reliability, and security rules |
| `core/*.md` | Per-module interface specifications under `backend/core/` |
| `app/*.md` | Per-module interface specifications under `backend/app/` |
```

### `docs/for_ai/project/PROJECT_STATUS.md`
```markdown
# Project Status

## 1. What We Want to Do
- Summary of the desired tool/web app and motivation.

## 2. Current State Analysis
- Existing workflow, bottlenecks, and pain points.

## 3. Problem / Objective Definition
- Primary problem this project resolves.

## 4. Targets & Rationale
| Candidate Target | Pros | Cons | Decision & Why |
| :--- | :--- | :--- | :--- |
| Target A | ... | ... | **Selected**: ... |
| Target B | ... | ... | Rejected: ... |

## 5. Approach & Rationale
| Candidate Approach | Pros | Cons | Decision & Why |
| :--- | :--- | :--- | :--- |
| Approach 1 | ... | ... | **Selected**: ... |
| Approach 2 | ... | ... | Rejected: ... |

## 6. Schedule
| Milestone | Target Date | Deliverable |
| :--- | :---: | :--- |
| M1: Initial Skeleton | YYYY-MM-DD | Base layout, quality gate, and smoke tests |

## 7. Current Progress
- [x] Initial template setup
- [ ] Feature implementation

## 8. Next Actions
1. Define domain modules under `backend/app/`, update `docs/for_ai/MODULE_INDEX.md`, and add tests under `tests/`.
```

### `tests/README.md`
```markdown
# Test Catalog & Low-Cost Verification Guide

> **For AI Agents**: Do NOT read all test source files upfront. Run the commands below. All tests must pass on headless Linux CI (`.github/workflows/test.yml`) without local paths or credentials.

## 1. Quick Execution Commands
| Tier | When to Run | Command | Expected Output |
| :--- | :--- | :--- | :--- |
| **Smoke (Syntax & Quality)** | After every edit | `python -B -m compileall -q backend scripts tests; python -B scripts/check_quality.py` | `[OK] Quality checks passed.` |
| **Full (Pytest / CI)** | Before commit / PR / release | `python -B -m pytest` | Exit code `0`, all passed |
| **Node / Web (If present)** | Before commit / PR / release | `CI=true npm --prefix frontend/web test` (or `node --check`) | Exit code `0`, all passed |

## 2. Black-Box Tests (`tests/blackbox/test_<script>.py`)
| Test File | Target Module | Verified Conditions & Cases | Expected Result |
| :--- | :--- | :--- | :--- |
| `tests/blackbox/test_<script>.py` | `backend/app/<script>.py` | 1. Normal input<br>2. Boundary / missing value<br>3. Error handling (mocked, headless-safe) | All cases `passed` |

## 3. Integration Tests (`tests/integration/test_<feature>.py`)
| Test File | Target Feature | Verified Scenario | Expected Result |
| :--- | :--- | :--- | :--- |
| `tests/integration/test_<feature>.py` | End-to-end feature flow | Multi-module interaction & output verification | All cases `passed` |

## 4. Integration Test Design Criteria
1. **Boundary & Pipeline Scope**: Verify end-to-end data flow across `backend/main.py` -> `backend/app/*` -> `backend/core/*`.
2. **Real I/O vs. Mock Boundary**: Use real local filesystem I/O inside pytest `tmp_path` and SQLite/in-memory stores; mock only external network APIs (HTTP, GCP, SMTP) and external binaries.
3. **Failure Injection & Rollback**: Test missing config keys, malformed inputs, and simulated timeouts/errors to verify fail-closed recovery without data corruption.
4. **Zero Resource Leak**: Assert all file handles, DB/HTTP clients, and threads close cleanly with no leftover files outside `tmp_path`.
```

---

## 6. Cloud Web / Cloud Run 設計要点（商用・公開レベル対応）

Web アプリ（FastAPI + Cloud Run + Firestore / SQLite + Vanilla ES Modules）を構築・移行する場合は、以下を標準装備とする。

1. **バックエンド防御・コスト最適化**:
   - **入力境界**: 設定 JSON の最大バイト数（例: `32,768` bytes）とネスト深さ上限（例: `8`）を Pydantic `@field_validator` で検証。さらに HTTP ボディ上限ミドルウェア（超過時 `413`）を適用。
   - **レート制限とプロキシ信頼**: 読み取り（`RATE_LIMIT_RPM=120`）と書き込み（`WRITE_RATE_LIMIT_RPM=20`）を別バケットにし、静的アセット（`/css/`, `/js/`, `/i18n/`, `/favicon.ico`）を除外。`X-Forwarded-For` は `TRUST_PROXY_HEADERS=true`（Cloud Run 等信頼プロキシ配下）時のみ参照する。
   - **セッション即時失効・厳格 CSRF**: Cookie に `session_version`（`sv`）を埋め込み、キャッシュ済みユーザーでも `disabled` または `sv` 不一致で即座に未認証化。`PUBLIC_BASE_URL` 設定時は `Host` ヘッダを信用せず設定済み Origin のみ許可。OAuth の `next` リダイレクトは単一 `/` 始まりの相対パスのみ許可（オープンリダイレクト防止）。OAuth 取得アバター URL は `https://` のみ採用。
   - **キャッシュ・コネクション共有**: `lifespan` で `httpx.AsyncClient(timeout=10.0)` と TTL キャッシュ（ユーザー / ヘルス / 設定 / フィードバック）を共有し終了時に `aclose()`。SQLite ローカル開発時は `WAL` + `synchronous=NORMAL` + `foreign_keys=ON` + `busy_timeout=5000` を有効化。
   - **グループ権限制御**: 招待コード衝突リトライ、上限 50 名（409）、設定変更・改名はオーナー/管理者限定、脱退 API（オーナー脱退は 400）。
2. **フロントエンド（モバイル / iOS WebKit / 読込最適化）**:
   - `viewport-fit=cover`、`input/select/textarea` の `font-size: 16px`（自動ズーム防止）、縦長時 `position: fixed` ナビ親（`.top-bar` 等）への `backdrop-filter` 禁止（iOS WebKit バグ回避）。
   - ブート時は `Promise.all([loadI18n(), apiFetch("/api/auth/me")])` で並列取得し、サブビューは動的 `import()` で遅延読込する。
   - **`modulepreload` の URL 一致**: `NoStoreStaticMiddleware` が `.js` に `no-cache, must-revalidate` を返すため、`<link rel="modulepreload">` とモジュール内 `import` は `?v=` 無しの同一パスに揃える（`i18n.js` 等の状態を持つモジュールが `?v=` 有無で二重評価されるのを防ぐ）。CSS・エントリ `<script src="/js/main.js?v=X.Y.Z">`・`ASSET_VERSION` のみバージョンを揃える。
3. **インフラ（Terraform / Cloud Run デフォルト安全設定）**:
   - Cloud Run: `min_instance_count = 0`、`max_instance_count = 1`（開始時）、`timeout = "30s"`、`max_instance_request_concurrency = 80`、`cpu_idle = true`、`memory = "512Mi"`。
   - Artifact Registry: 最新 3 世代保持 + 30 日経過イメージ削除の `cleanup_policies` を標準設定。

---

## 7. 設定・Git・CI ひな型（全文）

### `pytest.ini`
```ini
[pytest]
testpaths = tests
pythonpath = .
addopts = -q
```

### `settings/requirements.txt`
```text
# Pinned Python dependencies (installed via pip install -r settings/requirements.txt)
pytest==8.3.4
```

### `settings/app_setting.sample.json`
```json
{
    "tool_identity": {
        "tool_code": "SAMPLE_TOOL",
        "tool_name": "Sample Tool",
        "tool_version": "1.0.0"
    },
    "governance_configuration": {
        "auth_required": false,
        "min_supported_version": "1.0.0",
        "mock_domain_db": {
            "target_db_host": "localhost",
            "target_db_port": 5432,
            "target_db_name": "sample_db"
        }
    },
    "telemetry_configuration": {
        "enabled": false,
        "timeout_seconds": 2.0
    },
    "update_configuration": {
        "update_source_prod": ""
    },
    "pylib": []
}
```

### `.gitignore`
```text
# Runtime & virtual environments
.embeddablepython/
.venv/
venv/

# Anchored runtime data & secrets (keep backend/data/ safe)
/data/
!/data/.gitkeep
!/data/log/.gitkeep
!/data/save/.gitkeep
!/data/temp/.gitkeep
/.env
/.env.*
!/.env.example
/settings/app_setting.json
!/settings/app_setting.sample.json
*.db
*.db-shm
*.db-wal
*.session_secret
*.pem
*.key

# Caches, build outputs, & logs
__pycache__/
*.py[cod]
.pytest_cache/
node_modules/
dist/
build/
.agents/
temp-*.html
*.log
```

### `.gitattributes`
```text
* text=auto eol=lf
*.bat text eol=crlf
*.cmd text eol=crlf
*.ps1 text eol=crlf
*.py text eol=lf
*.ts text eol=lf
*.tsx text eol=lf
*.js text eol=lf
*.json text eol=lf
*.yml text eol=lf
*.yaml text eol=lf
*.md text eol=lf
*.sh text eol=lf
```

### `.github/workflows/test.yml`
```yaml
name: Automated Tests

on:
  push:
    branches: [ main, master ]
  pull_request:
    branches: [ main, master ]

jobs:
  test-python:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Read requested Python version from settings/core/library_info.json
        id: pyver
        run: |
          if [ -f settings/core/library_info.json ]; then
            VER=$(python3 -c "import json; print(json.load(open('settings/core/library_info.json', encoding='utf-8')).get('python_version', '3.12'))")
          else
            VER="3.12"
          fi
          echo "version=$VER" >> "$GITHUB_OUTPUT"

      - name: Set up requested Python version
        id: setup_requested
        continue-on-error: true
        uses: actions/setup-python@v5
        with:
          python-version: ${{ steps.pyver.outputs.version }}
          allow-prereleases: true

      - name: Fallback to Python 3.13 if unavailable
        if: steps.setup_requested.outcome == 'failure'
        uses: actions/setup-python@v5
        with:
          python-version: "3.13"

      - name: Install Python dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install pytest
          if [ -f settings/core/requirements.lock ]; then python -m pip install -r settings/core/requirements.lock; fi
          if [ -f settings/requirements.txt ]; then python -m pip install -r settings/requirements.txt; fi

      - name: Run compile, quality gate, and pytest
        env:
          PYTHONPATH: .
        run: |
          python -B -m compileall -q backend scripts tests
          if [ -f scripts/check_quality.py ]; then python -B scripts/check_quality.py; fi
          python -B -m pytest

  test-node:
    runs-on: ubuntu-latest
    if: hashFiles('frontend/web/package.json') != ''
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Node.js
        uses: actions/setup-node@v4
        with:
          node-version: "22"

      - name: Install and run Node tests (frontend/web)
        env:
          CI: "true"
        run: |
          npm --prefix frontend/web ci
          npm --prefix frontend/web test
```

---

## 8. 共通コア＆品質ゲートスクリプト（全文・コピー用）

### `backend/core/core_env.py`
```python
"""
Name:
    core_env

Description:
    Shared environment-variable readers with strict whitespace stripping.

Requires:
    None

Remarks:
    Strips trailing newlines caused by PowerShell pipe inputs into secrets.

Version:
    v1.1.0 (2026/12/18) [@Armordill0] Add standard compact header and import groups
"""

from __future__ import annotations

# Standard library
import os


def get_env(name: str, default: str = "") -> str:
    """Return a stripped environment variable value or default when unset."""
    raw = os.environ.get(name)
    if raw is None:
        return default.strip()
    return raw.strip()


def get_bool_env(name: str, default: bool = False) -> bool:
    """Parse a boolean environment variable safely."""
    raw = get_env(name)
    if not raw:
        return default
    lowered = raw.lower()
    if lowered in {"1", "true", "yes", "on"}:
        return True
    if lowered in {"0", "false", "no", "off"}:
        return False
    return default


def get_int_env(name: str, default: int) -> int:
    """Parse an integer environment variable, returning default on invalid input."""
    raw = get_env(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def get_csv_env(name: str, *, lowercase: bool = False) -> tuple[str, ...]:
    """Parse a comma-separated environment variable into a deduplicated tuple."""
    raw = get_env(name)
    if not raw:
        return ()
    items: list[str] = []
    seen: set[str] = set()
    for part in raw.split(","):
        cleaned = part.strip()
        if lowercase:
            cleaned = cleaned.lower()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            items.append(cleaned)
    return tuple(items)
```

### `scripts/check_quality.py`
```python
"""
Name:
    check_quality

Description:
    Repository quality gate enforcing line limits, i18n parity, secret scan,
    ignore anchors, legacy path bans, and MODULE_INDEX.md synchronization.

Requires:
    None (Python standard library only)

Remarks:
    Shared identically across python-core (L2), python-core-local (L3), and python-core-web (L3).

Version:
    v1.1.0 (2026/12/18) [@Armordill0] Scan all frontend scripts, skip dist/build, add header
"""

from __future__ import annotations

# Standard library
import argparse
import json
from pathlib import Path
import re
import sys

DEFAULT_MAX_LINES = 500
LINE_CHECK_ROOTS = ("backend", "frontend", "scripts", "tests")
LINE_CHECK_EXTS = {".py", ".js", ".ts", ".tsx", ".css", ".html"}
SKIP_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".embeddablepython",
    "dist",
    "build",
}
BINARY_EXTS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".db",
    ".sqlite",
    ".zip",
    ".gz",
    ".pyc",
}
SECRET_PATTERNS = (
    ("Google API key", re.compile(r"AIza[0-9A-Za-z\-_]{35}")),
    ("GitHub PAT", re.compile(r"gh[po]_[0-9A-Za-z]{36}")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Riot API key", re.compile(r"RGAPI-[0-9A-Za-z\-]{20,}")),
    ("OpenAI-style key", re.compile(r"\bsk-[0-9A-Za-z]{32,}\b")),
)
LEGACY_PATH_PATTERN = re.compile(
    r"\b(Scripts|Settings|Docs|Tests|Frontend)/|\bScripts\.(Core|User|main)\b|from Core\.|import Core\."
)


def _should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def _load_allowlist(repo_root: Path) -> dict[str, str]:
    allowlist_path = repo_root / "settings" / "core" / "quality_allowlist.json"
    if not allowlist_path.is_file():
        return {}
    data = json.loads(allowlist_path.read_text(encoding="utf-8"))
    raw = data.get("max_lines_allowlist", {})
    return {str(k): str(v) for k, v in raw.items()} if isinstance(raw, dict) else {}


def check_line_limits(repo_root: Path, max_lines: int) -> list[str]:
    """Ensure source files stay within max_lines unless explicitly allowlisted."""
    errors: list[str] = []
    allowlist = _load_allowlist(repo_root)
    for folder in LINE_CHECK_ROOTS:
        root_dir = repo_root / folder
        if not root_dir.is_dir():
            continue
        for file_path in root_dir.rglob("*"):
            if not file_path.is_file() or _should_skip(file_path):
                continue
            if file_path.suffix.lower() not in LINE_CHECK_EXTS:
                continue
            rel = file_path.relative_to(repo_root).as_posix()
            if rel in allowlist:
                continue
            line_count = len(file_path.read_text(encoding="utf-8", errors="replace").splitlines())
            if line_count > max_lines:
                errors.append(f"Line limit exceeded ({line_count} > {max_lines}): {rel}")
    return errors


def _flatten_keys(obj: object, prefix: str = "") -> set[str]:
    keys: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            full = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict):
                keys.update(_flatten_keys(v, full))
            else:
                keys.add(full)
    return keys


def _check_i18n_dir(i18n_dir: Path) -> list[str]:
    if not i18n_dir.is_dir():
        return []
    errors: list[str] = []
    parsed: dict[str, set[str]] = {}
    for json_file in sorted(i18n_dir.glob("*.json")):
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid i18n JSON ({i18n_dir.as_posix()}/{json_file.name}): {exc}")
            continue
        parsed[json_file.name] = _flatten_keys(data)

    if "ja.json" in parsed and "en.json" in parsed:
        missing_en = sorted(parsed["ja.json"] - parsed["en.json"])
        missing_ja = sorted(parsed["en.json"] - parsed["ja.json"])
        if missing_en:
            errors.append(f"i18n keys missing in {i18n_dir.name}/en.json: {', '.join(missing_en)}")
        if missing_ja:
            errors.append(f"i18n keys missing in {i18n_dir.name}/ja.json: {', '.join(missing_ja)}")
    return errors


def check_i18n(repo_root: Path) -> list[str]:
    """Validate frontend i18n JSON syntax and key parity between ja.json and en.json."""
    errors: list[str] = []
    for candidate in (
        repo_root / "frontend" / "web" / "i18n",
        repo_root / "frontend" / "shared" / "i18n",
    ):
        errors.extend(_check_i18n_dir(candidate))
    return errors


def check_secrets(repo_root: Path) -> list[str]:
    """Scan repository text files for accidental secret patterns."""
    errors: list[str] = []
    self_path = Path(__file__).resolve()
    for file_path in repo_root.rglob("*"):
        if not file_path.is_file() or _should_skip(file_path):
            continue
        if file_path.resolve() == self_path:
            continue
        if file_path.suffix.lower() in BINARY_EXTS or file_path.name == ".env.example":
            continue
        if file_path.name == ".env" or file_path.name.startswith(".env."):
            errors.append(f"Forbidden .env file in workspace: {file_path.relative_to(repo_root)}")
            continue
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        rel = file_path.relative_to(repo_root).as_posix()
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(content):
                errors.append(f"Potential {label} detected in {rel}")
    return errors


def check_ignore_anchors(repo_root: Path) -> list[str]:
    """Verify .dockerignore and .gcloudignore anchor /data/ at repo root."""
    errors: list[str] = []
    for name in (".dockerignore", ".gcloudignore"):
        ignore_file = repo_root / name
        if not ignore_file.is_file():
            continue
        lines = [line.strip() for line in ignore_file.read_text(encoding="utf-8").splitlines()]
        for idx, line in enumerate(lines, start=1):
            if line in {"data/", "Data/", "data", "Data"}:
                errors.append(
                    f"{name}:{idx} uses unanchored '{line}'; anchor as '/data/' to protect backend/app/data/."
                )
    return errors


def check_legacy_paths(repo_root: Path) -> list[str]:
    """Disallow stray legacy PascalCase directory/import references."""
    errors: list[str] = []
    self_path = Path(__file__).resolve()
    for file_path in repo_root.rglob("*"):
        if not file_path.is_file() or _should_skip(file_path):
            continue
        if file_path.resolve() == self_path or file_path.suffix.lower() in BINARY_EXTS:
            continue
        rel = file_path.relative_to(repo_root).as_posix()
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(content.splitlines(), start=1):
            if ".venv/Scripts/" in line or "Assets/" in line:
                continue
            match = LEGACY_PATH_PATTERN.search(line)
            if match:
                errors.append(f"Legacy PascalCase reference '{match.group(0)}' in {rel}:{idx}")
    return errors


def check_module_index(repo_root: Path) -> list[str]:
    """Ensure every backend/scripts/frontend JS module is listed in docs/for_ai/MODULE_INDEX.md."""
    index_path = repo_root / "docs" / "for_ai" / "MODULE_INDEX.md"
    if not index_path.is_file():
        return []
    index_text = index_path.read_text(encoding="utf-8")
    errors: list[str] = []
    candidates: list[Path] = []
    for root_name, ext in (("backend", ".py"), ("scripts", ".py")):
        folder = repo_root / root_name
        if folder.is_dir():
            candidates.extend(
                p for p in folder.rglob(f"*{ext}") if not _should_skip(p) and p.name != "__init__.py"
            )
    frontend_dir = repo_root / "frontend"
    if frontend_dir.is_dir():
        candidates.extend(
            p
            for p in frontend_dir.rglob("*")
            if p.is_file() and p.suffix.lower() in {".js", ".ts", ".tsx"} and not _should_skip(p)
        )

    for file_path in sorted(candidates):
        rel = file_path.relative_to(repo_root).as_posix()
        if rel not in index_text:
            errors.append(f"Missing module in docs/for_ai/MODULE_INDEX.md: {rel}")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run repository quality checks.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--max-lines", type=int, default=DEFAULT_MAX_LINES)
    args = parser.parse_args(argv)

    repo_root = args.root.resolve()
    errors: list[str] = []
    errors.extend(check_line_limits(repo_root, args.max_lines))
    errors.extend(check_i18n(repo_root))
    errors.extend(check_secrets(repo_root))
    errors.extend(check_ignore_anchors(repo_root))
    errors.extend(check_legacy_paths(repo_root))
    errors.extend(check_module_index(repo_root))

    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print("[OK] Quality checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
