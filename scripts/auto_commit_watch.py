"""Debounced, source-only Git auto-commit and push watcher for Windows."""

from __future__ import annotations

import os
import hashlib
import subprocess
import time
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_PATH = ROOT / "logs" / "auto_commit_watch.log"
POLL_SECONDS = 5
QUIET_SECONDS = 30
PUSH_RETRY_SECONDS = 300
SOURCE_SUFFIXES = {
    ".bat",
    ".c",
    ".cc",
    ".cpp",
    ".cs",
    ".css",
    ".go",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".md",
    ".py",
    ".ps1",
    ".rb",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}
ALLOWED_NAMES = {".gitignore", ".gitattributes", ".env.example"}
IGNORED_PARTS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "inputs",
    "outputs",
    "sessions",
    "logs",
    "antigravity_queue",
    "video_frames",
    "video_frames_v2",
}
SENSITIVE_SUFFIXES = {".key", ".pem", ".p12", ".pfx", ".sqlite", ".sqlite3"}


def log(message: str) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as handle:
        handle.write(f"{datetime.now().astimezone().isoformat(timespec='seconds')} {message}\n")


def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess[bytes]:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GCM_INTERACTIVE"] = "Never"
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=check,
    )


def is_source_path(raw_path: str) -> bool:
    path = Path(raw_path.replace("\\", "/"))
    parts = {part.lower() for part in path.parts}
    name = path.name.lower()
    if parts & IGNORED_PARTS:
        return False
    if name == ".env.example":
        return True
    if name.startswith(".env") or name in {"credentials.json", "token.json"}:
        return False
    if path.suffix.lower() in SENSITIVE_SUFFIXES:
        return False
    return name in ALLOWED_NAMES or path.suffix.lower() in SOURCE_SUFFIXES


def changed_source_paths() -> list[str]:
    result = run_git("status", "--porcelain=v1", "-z", "--untracked-files=all")
    fields = result.stdout.split(b"\0")
    found: set[str] = set()
    skip_original = False
    for field in fields:
        if not field:
            continue
        decoded = field.decode("utf-8", errors="replace")
        if skip_original:
            skip_original = False
            continue
        status = decoded[:2]
        path = decoded[3:]
        if "R" in status or "C" in status:
            skip_original = True
        if path and is_source_path(path):
            found.add(path)
    return sorted(found)


def source_signature(paths: list[str]) -> tuple[tuple[str, str], ...]:
    signature: list[tuple[str, str]] = []
    for raw_path in paths:
        path = ROOT / Path(raw_path)
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except FileNotFoundError:
            digest = "<deleted>"
        signature.append((raw_path, digest))
    return tuple(signature)


def staged_paths() -> list[str]:
    result = run_git("diff", "--cached", "--name-only", "-z")
    return [item.decode("utf-8", errors="replace") for item in result.stdout.split(b"\0") if item]


def push_pending_commits() -> bool:
    ahead = run_git("rev-list", "--count", "@{u}..HEAD", check=False)
    if ahead.returncode != 0:
        # A new branch has no upstream yet; the first push establishes it.
        current = run_git("branch", "--show-current").stdout.decode().strip()
        result = run_git("push", "--set-upstream", "origin", current, check=False)
    elif int(ahead.stdout.strip() or b"0") > 0:
        result = run_git("push", check=False)
    else:
        return True
    log(result.stdout.decode("utf-8", errors="replace").strip())
    return result.returncode == 0


def commit_and_push(paths: list[str]) -> bool:
    run_git("add", "--", *paths)
    staged = staged_paths()
    if not staged:
        return False
    unsafe = [path for path in staged if not is_source_path(path)]
    if unsafe:
        log("Skipped commit because non-source files are staged: " + ", ".join(unsafe))
        return False
    checked = run_git("diff", "--cached", "--check", check=False)
    if checked.returncode:
        log("Skipped commit because `git diff --cached --check` found whitespace errors: " +
            checked.stdout.decode("utf-8", errors="replace").strip())
        return False
    message = f"Auto-commit source update ({len(staged)} files)"
    result = run_git("commit", "-m", message, check=False)
    log(result.stdout.decode("utf-8", errors="replace").strip())
    if result.returncode == 0:
        push_pending_commits()
        return True
    return False


def main() -> None:
    log(f"Watcher started for {ROOT}")
    previous_signature: tuple[str, ...] = ()
    stable_since: float | None = None
    last_push_attempt = 0.0
    while True:
        try:
            paths = changed_source_paths()
            signature = source_signature(paths)
            if signature != previous_signature:
                previous_signature = signature
                stable_since = time.monotonic() if paths else None
            elif paths and stable_since is not None and time.monotonic() - stable_since >= QUIET_SECONDS:
                # Leave unrelated staged files untouched and out of the automatic commit.
                existing = staged_paths()
                if all(is_source_path(path) for path in existing):
                    if commit_and_push(paths):
                        last_push_attempt = time.monotonic()
                else:
                    log("Paused auto-commit because unrelated files are already staged")
                previous_signature = ()
                stable_since = None
            elif not paths:
                # Retry a previously committed but not yet pushed update when credentials return.
                now = time.monotonic()
                if now - last_push_attempt >= PUSH_RETRY_SECONDS:
                    push_pending_commits()
                    last_push_attempt = now
            time.sleep(POLL_SECONDS)
        except Exception as exc:  # Keep the scheduled watcher alive after transient network errors.
            log(f"Watcher error: {type(exc).__name__}: {exc}")
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
