"""Git subprocess boundary for git-fengshui."""

from __future__ import annotations

import subprocess
from pathlib import Path


class GitRepoError(RuntimeError):
    """Raised when git commands fail or path is not a git repository."""


def _run_git(repo: Path, args: list[str], stdin_bytes: bytes | None = None) -> bytes:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        input=stdin_bytes,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise GitRepoError(f"git {' '.join(args)} failed: {err}")
    return proc.stdout


def list_tracked_files(repo: Path) -> list[str]:
    out = _run_git(repo, ["ls-files"]).decode("utf-8", errors="replace")
    return [line for line in out.splitlines() if line.strip()]


def get_head_hash(repo: Path) -> str:
    return _run_git(repo, ["rev-parse", "HEAD"]).decode("ascii").strip()


def get_raw_commit(repo: Path, rev: str = "HEAD") -> bytes:
    return _run_git(repo, ["cat-file", "commit", rev])


def write_commit_object(repo: Path, payload: bytes) -> str:
    return _run_git(repo, ["hash-object", "-t", "commit", "-w", "--stdin"], stdin_bytes=payload).decode("ascii").strip()


def move_head_soft(repo: Path, new_hash: str) -> None:
    _run_git(repo, ["reset", "--soft", new_hash])
