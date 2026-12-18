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
