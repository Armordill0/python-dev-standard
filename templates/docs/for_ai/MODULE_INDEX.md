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
