"""spec-tools preflight — all git checks of a writing skill in one call.

Prints one result line followed by details:
    RESULT: OK | SWITCH | RESUME | STOP
Exit code: 0 for OK / SWITCH / RESUME, 1 for STOP, 2 for usage errors.
The tool never changes anything; the agent executes the printed commands.
"""

from __future__ import annotations

import fnmatch
import re

import gitinfo
from model import Spec

PLANNING = {"01-clarify", "02-analyze", "03-constrain", "04-validate", "05-generate-plan", "07-evolve", "08-bugfix"}
SKILLS = PLANNING | {"06-implement"}

# Files a planning skill may already have changed itself (interrupted run) or that are the user's intake.
OWN_FILES = {
    "01-clarify": ["spec/proposal.md", "spec/requirements.md", "spec/deviations.md", "spec/extensions.md"],
    "02-analyze": ["spec/acceptance_criteria.md"],
    "03-constrain": ["spec/constraints.md", "spec/deviations.md"],
    "04-validate": ["spec/status_review.md", "spec/requirements.md", "spec/acceptance_criteria.md",
                    "spec/constraints.md", "spec/deviations.md", "spec/extensions.md"],
    "05-generate-plan": ["spec/master_index.md", "spec/plans/*", "spec/status/*"],
    "07-evolve": ["spec/evolutions/*", "spec/requirements.md", "spec/acceptance_criteria.md", "spec/constraints.md",
                  "spec/deviations.md", "spec/extensions.md", "spec/master_index.md", "spec/plans/*", "spec/status/*"],
    "08-bugfix": ["spec/bugs/*", "spec/requirements.md", "spec/acceptance_criteria.md", "spec/deviations.md",
                  "spec/master_index.md", "spec/plans/*", "spec/status/*"],
}


def _target_patterns(target: str | None) -> list[str]:
    if not target:
        return []
    t = target.strip().rstrip("/\\").replace("\\", "/")
    m = re.search(r"(evolution-\d{3})", t)
    if m:
        return [f"spec/evolutions/{m.group(1)}-*/*", f"spec/evolutions/{m.group(1)}-*/**"]
    m = re.search(r"(bug-\d{3})", t)
    if m:
        return [f"spec/bugs/{m.group(1)}-*/*", f"spec/bugs/{m.group(1)}-*/**"]
    return []


def _match(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def _merge_cmds(default: str, branch: str, epic_id: str, test: str = "<test command>") -> list[str]:
    return [f"{test} && git switch {default} && git merge --no-ff {branch} -m \"chore: merge {epic_id}\"",
            f"git push origin {default}"]


def run(spec: Spec, skill: str, target: str | None) -> int:
    if skill not in SKILLS:
        print(f"spec-tools preflight: unknown skill '{skill}' (expected one of: {', '.join(sorted(SKILLS))})")
        return 2
    root = spec.root
    lines: list[str] = []
    notes: list[str] = []

    def finish(result: str, reason: str = "", commands: list[str] | None = None, extra: list[str] | None = None) -> int:
        print(f"RESULT: {result}")
        if reason:
            print(f"reason: {reason}")
        for l in lines + (extra or []):
            print(l)
        if commands:
            print("commands:")
            for c in commands:
                print(f"  {c}")
        for n in notes:
            print(f"note: {n}")
        return 1 if result == "STOP" else 0

    # C1 — repository
    repo = gitinfo.is_repo(root)
    if repo == 127:
        return finish("STOP", "git is not installed or not on PATH")
    if repo != 0:
        return finish("STOP", "not a git repository — ask the user whether to initialize one",
                      ["git init -b main", "git add -A", "git commit -m \"chore: initial commit with SDD pipeline\""])
    default = gitinfo.default_branch(root)
    branch = gitinfo.current_branch(root)
    if not default:
        return finish("STOP", "no default branch (neither main nor master exists) — ask the user")
    lines.append(f"branch: {branch or '(detached HEAD)'}")
    lines.append(f"default: {default}")

    # C4 — reminder only
    n = gitinfo.unpushed(root, default)
    if n:
        notes.append(f"{default} has {n} unpushed commit(s) — remind the user to push (never push yourself)")

    # C3 — COMPLETE epics (status read from their own branch) not merged into default
    unmerged = gitinfo.unmerged_epic_branches(spec, default) if gitinfo.has_commits(root) else []
    complete = [b for b in unmerged if b.global_status == "COMPLETE"]
    if complete:
        cmd = spec.build_commands()
        test = next((cmd[k] for k in ("Full verification", "Unit tests") if cmd.get(k, "–") not in ("", "–", "-")), "<test command>")
        cmds = [c for b in complete for c in _merge_cmds(default, b.branch, b.epic_id, test)]
        return finish("STOP", "HARD STOP: completed epic(s) not merged into " + default + ": "
                      + ", ".join(f"{b.epic_id} ({b.branch})" for b in complete)
                      + " — the user merges and pushes, then re-run the skill", cmds)
    running = [b for b in unmerged if b.global_status != "COMPLETE"]
    if running:
        lines.append("unmerged epic branches (not complete): " + ", ".join(f"{b.branch} [{b.global_status or '?'}]" for b in running))

    dirty = gitinfo.dirty_files(root)

    # ---------------------------------------------------------------- planning skills
    if skill in PLANNING:
        if branch != default:
            reason = f"planning runs on {default}, current branch is {branch or 'detached HEAD'}"
            on_running_epic = any(b.branch == branch for b in running)
            if on_running_epic and not dirty:
                return finish("SWITCH", reason + f" — switch to {default} for planning; {branch} stays as it is (implementation continues there later)",
                              [f"git switch {default}"])
            if on_running_epic:
                return finish("STOP", reason + " — uncommitted changes on the Epic branch; ask the user to commit, stash or discard them first",
                              extra=["changed: " + f for f in dirty])
            cmds = [f"git switch {default}"] if not dirty else []
            return finish("STOP", reason + (" — ask the user whether this branch is finished and merged" if branch.startswith("epic/") else " — ask the user"), cmds)
        if not dirty:
            return finish("OK")
        allowed = OWN_FILES[skill] + _target_patterns(target)
        foreign = [f for f in dirty if not _match(f, allowed)]
        if foreign:
            return finish("STOP", "uncommitted changes that do not belong to this skill — ask the user to commit, stash or discard them (never do it yourself)",
                          extra=["foreign: " + f for f in foreign] + ["own: " + f for f in dirty if f not in foreign])
        return finish("RESUME", "only files of this skill are changed (interrupted run or the user's intake) — continue and include them in this skill's commit",
                      extra=["own: " + f for f in dirty])

    # ---------------------------------------------------------------- 06-implement
    active = spec.active_epic()
    if active is None:
        return finish("STOP", "no active epic (nothing NOT_STARTED with completed dependencies, nothing IN_PROGRESS)")
    plan = spec.plan(active.epic_id)
    if plan is None:
        return finish("STOP", f"active epic {active.epic_id} has no plan file")
    expected = plan.expected_branch
    lines.append(f"active epic: {active.epic_id} ({active.global_status})")
    lines.append(f"expected branch: {expected}")
    exists = gitinfo.git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{expected}")[0] == 0

    if branch != expected:
        if branch == default:
            if dirty:
                return finish("STOP", f"uncommitted changes on {default} — ask the user to commit, stash or discard them before switching",
                              extra=["changed: " + f for f in dirty])
            return finish("SWITCH", f"switch to the branch of {active.epic_id}",
                          [f"git switch {expected}" if exists else f"git switch -c {expected}"])
        if branch.startswith("epic/"):
            return finish("STOP", f"on {branch}, but the active epic is {active.epic_id} ({expected}) — ask the user whether {branch} is finished and merged")
        return finish("STOP", f"on {branch or 'detached HEAD'}, expected {expected} — ask the user")

    # Resume detection (also runs on a clean tree: a BLOCKED task must be decided by the user)
    sf = spec.status_file(plan)
    if sf is None:
        return finish("STOP", f"status file of {active.epic_id} missing", extra=["changed: " + f for f in dirty])
    current = next((ph for ph in sf.phases if ph.status != "COMPLETE"), None)
    phase_ids = {current.id} if current else set()
    phase_files: dict[str, set[str]] = {}
    for ph, t in plan.tasks():
        if ph.get("id") in phase_ids:
            fl = t.get("files") or {}
            phase_files[t.get("id")] = {str(x).replace("\\", "/") for k in ("create", "modify", "delete") for x in (fl.get(k) or [])}
    status_rel = f"spec/status/{plan.key}.md"
    allowed = (set().union(*phase_files.values()) if phase_files else set()) | {status_rel, plan.rel}
    foreign = [f for f in dirty if f not in allowed]
    if foreign:
        return finish("STOP", "uncommitted changes outside the current phase's task files — ask the user to commit, stash or discard them",
                      extra=["foreign: " + f for f in foreign])
    code = [f for f in dirty if f not in (status_rel, plan.rel)]
    changed = ["changed: " + f for f in dirty]
    tasks = current.tasks if current else []

    def owner(cands):
        return [t for t in cands if code and set(code) <= phase_files.get(t.id, set())]

    blocked = [t for t in tasks if t.status == "BLOCKED"]
    if blocked:
        t = (owner(blocked) or blocked)[0]
        return finish("RESUME", "BLOCKED task — the user takes over: follow 06-implement § 1a / CLAUDE.md § 2.3 (show the logged reason, propose ways forward, do only what is approved)",
                      extra=[f"task: {t.id} (BLOCKED)"] + changed)
    if not dirty:
        return finish("OK")
    in_progress = [t for t in sf.all_tasks() if t.status == "IN_PROGRESS"]
    if len(in_progress) > 1:
        return finish("STOP", "more than one task IN_PROGRESS in the status file — ask the user",
                      extra=["in progress: " + ", ".join(t.id for t in in_progress)])
    if in_progress:
        return finish("RESUME", "interrupted task — follow Resume Mode (git-preflight.md § 3a)",
                      extra=[f"task: {in_progress[0].id}"] + changed)
    if not code:  # only the status file / own plan changed: edits of an interrupted run
        return finish("RESUME", "only the status file / plan changed — review the diff, then continue", extra=changed)
    started = owner([t for t in tasks if t.status == "NOT_STARTED"])
    if started:
        return finish("RESUME", "interrupted task (crash before the status update) — follow Resume Mode (git-preflight.md § 3a)",
                      extra=[f"task: {started[0].id}"] + changed)
    revised = owner([t for t in tasks if t.status == "COMPLETE"])
    if revised and current and current.checkpoint == "PENDING":
        return finish("RESUME", "uncommitted revision of a completed task while the checkpoint is PENDING (interrupted REVISE) — follow Resume Mode (git-preflight.md § 3a)",
                      extra=[f"task: {revised[0].id} (REVISE)"] + changed)
    return finish("STOP", "changes cannot be assigned to one task — ask the user", extra=changed)
