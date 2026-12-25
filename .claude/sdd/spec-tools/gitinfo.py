"""Shared read-only git helpers for spec-tools (preflight, status)."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from model import Spec, parse_status_file


def git(root: Path, *args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout.rstrip("\n")
    except FileNotFoundError:
        return 127, ""


def is_repo(root: Path) -> int:
    """0 = repo, 1 = not a repo, 127 = git missing."""
    rc, _ = git(root, "rev-parse", "--is-inside-work-tree")
    return 0 if rc == 0 else (127 if rc == 127 else 1)


def current_branch(root: Path) -> str:
    return git(root, "branch", "--show-current")[1].strip()


def has_commits(root: Path) -> bool:
    return git(root, "rev-parse", "--verify", "--quiet", "HEAD")[0] == 0


def default_branch(root: Path) -> str:
    for name in ("main", "master"):
        if git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{name}")[0] == 0:
            return name
    if not has_commits(root) and current_branch(root) in ("main", "master"):
        return current_branch(root)
    return ""


def dirty_files(root: Path) -> list[str]:
    """Paths with uncommitted changes (tracked or untracked), relative to the repo root, '/' separated."""
    _, out = git(root, "status", "--porcelain", "--untracked-files=all")
    files = []
    for line in out.splitlines():
        if len(line) < 4:
            continue
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        path = path.strip().strip('"')
        if "/__pycache__/" in f"/{path}" or path.endswith(".pyc"):
            continue  # Python bytecode is never a real change (spec-tools itself may create it)
        if path == "sdd-retro-backlog.md":
            continue  # local retro notes (sdd-retro), never part of the project
        files.append(path)
    return files


def unpushed(root: Path, branch: str) -> int | None:
    rc, upstream = git(root, "rev-parse", "--abbrev-ref", f"{branch}@{{upstream}}")
    if rc != 0 or not upstream:
        return None
    rc, n = git(root, "rev-list", "--count", f"{upstream}..{branch}")
    return int(n) if rc == 0 and n.isdigit() else None


@dataclass
class EpicBranch:
    branch: str
    epic_id: str
    global_status: str   # as recorded on the branch itself ('' if unreadable)
    status_file: object = None   # parsed StatusFile from the branch, or None


def unmerged_epic_branches(spec: Spec, default: str) -> list[EpicBranch]:
    """Epic branches not merged into <default>, with the Global Status read from the branch itself."""
    _, out = git(spec.root, "branch", "--no-merged", default, "--list", "epic/*", "--format=%(refname:short)")
    result = []
    for b in (x.strip() for x in out.splitlines() if x.strip()):
        m = re.fullmatch(r"epic/(\d{2})-(.+)", b)
        if not m:
            continue
        key = f"epic-{m.group(1)}-{m.group(2)}"
        rc, text = git(spec.root, "show", f"{b}:spec/status/{key}.md")
        sf = parse_status_file(text, f"spec/status/{key}.md") if rc == 0 else None
        result.append(EpicBranch(b, f"epic-{m.group(1)}", sf.global_status if sf else "", sf))
    return result
