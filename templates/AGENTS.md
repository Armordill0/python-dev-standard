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
