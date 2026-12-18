# Python チーム開発標準テンプレート（VSCode / AI エージェント対応版）

社内の既存 Python プロジェクトや新規プロジェクト（Windows ローカルツール／Cloud Run Web アプリ）へ、**「低トークン・高再現性・エージェント横断・セキュア」** の開発環境標準を適用するための公開テンプレート＆導入キットです。

## 特徴
- **4階層アーキテクチャ & PEP 8 小文字 7フォルダ構成**:
  - ルート直下を `backend/`（`core/`, `app/`）・`data/`・`docs/`（`for_ai/`, `for_developers/`）・`frontend/`（`web/` ほか予約領域）・`scripts/`・`settings/`・`tests/` に統一。
  - L1（ランタイム/Docker）→ L2（共通基盤）→ L3（Local Windows / Cloud Web）→ L4（個別ツール/アプリ）の責務分離。
- **ルールの正本一本化（`AGENTS.md`）**：Claude Code / Cline / Kilo Code / Antigravity がすべて同じ `AGENTS.md` を参照する橋渡しファイルを用意。
- **低トークン設計（`docs/for_ai/MODULE_INDEX.md` + `tests/README.md`）**：
  - `docs/for_ai/MODULE_INDEX.md` でファイル責務を先に確認し、全ソース走査（grep）を抑制。
  - コード内コメント・docstring（`Args / Returns / Raises`）・ログ・`docs/for_ai/**`・`tests/README.md`・コミットは英語（半角 `()` / PEP 8 / 1ファイル 500行以内）、`docs/for_developers/**` とチャット応答は日本語。
- **自動品質ゲート（`scripts/check_quality.py`） & ヘッドレス CI**：
  - 500行上限、i18n JSON キー整合、シークレット混入、`/.dockerignore` / `/.gitignore` アンカー、旧大文字パス、および `MODULE_INDEX.md` 同期を自動検証。
- **フォルダ丸ごとダウンロード不可の環境に対応**：[`COMPANY_PYTHON_ENV_GUIDE.md`](./COMPANY_PYTHON_ENV_GUIDE.md) 1ファイルに全ルール・全ひな型・共通スクリプト（`core_env.py`, `check_quality.py`）の全文を収録。

## 含まれるファイル
- **[COMPANY_PYTHON_ENV_GUIDE.md](./COMPANY_PYTHON_ENV_GUIDE.md)**：**1ファイル完結版（テキスト全文収録）**。4階層設計、PEP 8 小文字7フォルダ構成（レガシー構成からの変換表付き）、会社ルール調整結果、全設定・ルールひな型、Cloud Web 防御/iOS WebKit 設計、`core_env.py` / `check_quality.py` 全文を1枚に凝縮。
- **[PROMPT_FOR_COMPANY_AI.md](./PROMPT_FOR_COMPANY_AI.md)**：VSCode の AI 拡張（Kilo Code / Claude Code / Cline / Antigravity）のチャット欄にそのまま貼り付けて既存環境を整備するプロンプト。
- **[templates/](./templates/)**：新規プロジェクトへそのままコピーして使えるひな型一式。
  - `AGENTS.md` / `CLAUDE.md` / `.clinerules` / `.kilocode/rules/guidelines.md`
  - `backend/core/core_env.py` / `scripts/check_quality.py`
  - `docs/README.md` / `docs/for_ai/{README.md,MODULE_INDEX.md,rules/coding_rules.md,project/PROJECT_STATUS.md}`
  - `settings/{requirements.txt,app_setting.sample.json}` / `tests/README.md`
  - `.github/workflows/test.yml` / `.gitignore` / `.gitattributes` / `pytest.ini`

## クイックスタート（会社環境など ZIP / git clone 不可の場合）
1. GitHub 上で **[PROMPT_FOR_COMPANY_AI.md](./PROMPT_FOR_COMPANY_AI.md)** と **[COMPANY_PYTHON_ENV_GUIDE.md](./COMPANY_PYTHON_ENV_GUIDE.md)** を開く（または Raw 表示でテキストコピーする）。
2. 対象プロジェクトを開いた VSCode の AI チャット欄へ `PROMPT_FOR_COMPANY_AI.md` の内容（必要に応じて `COMPANY_PYTHON_ENV_GUIDE.md` 全文）を貼り付けて実行する。
3. 既存リポジトリのフォルダ名（`Scripts/`, `Docs/` 等）をすぐ変更できない場合は、そのまま維持したうえで中身（`AGENTS.md` / 橋渡し / 英語 PEP 8 規約 / `MODULE_INDEX.md` / 品質ゲート / CI）だけを安全に適用する運用も選択可能。
