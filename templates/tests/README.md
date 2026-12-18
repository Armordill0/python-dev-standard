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
