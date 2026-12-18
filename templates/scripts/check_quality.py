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
