"""spec-tools status — read-only facts about the pipeline state (input for /sdd-status)."""

from __future__ import annotations

import re
import subprocess

from model import Spec, read_text


def git(spec: Spec, *args: str) -> tuple[int, str]:
    try:
        p = subprocess.run(["git", *args], cwd=spec.root, capture_output=True, text=True, encoding="utf-8")
        return p.returncode, p.stdout.strip()
    except FileNotFoundError:
        return 127, ""


def intake_status(path) -> str:
    text = read_text(path) or ""
    m = re.search(r"^\s*-\s+\*\*Status:\*\*\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else "UNKNOWN"


def run(spec: Spec) -> int:
    out: list[str] = ["# SDD Status (facts)", ""]

    # --- spec phase ---------------------------------------------------------
    out.append("## Spec phase")
    verdict = spec.verdict()
    phase_rows = [
        ("proposal", "spec/proposal.md", spec.exists("proposal")),
        ("01-clarify", "spec/requirements.md", spec.exists("requirements")),
        ("02-analyze", "spec/acceptance_criteria.md", spec.exists("acceptance_criteria")),
        ("03-constrain", "spec/constraints.md", spec.exists("constraints")),
        ("04-validate", f"spec/status_review.md (verdict: {verdict or '-'})", verdict == "PASS"),
        ("05-generate-plan", "spec/master_index.md", spec.exists("master_index")),
    ]
    for name, what, done in phase_rows:
        out.append(f"- {name}: {'DONE' if done else 'OPEN'} — {what}")
    next_spec = next((n for n, _, done in phase_rows[1:] if not done), None)
    out.append(f"- next spec step: {next_spec or 'none (spec phase complete)'}")

    # --- epics --------------------------------------------------------------
    out.append("")
    out.append("## Epics")
    rows = spec.index()
    plans = {p.epic_id: p for p in spec.plans()}
    # Progress of a running Epic lives on its unmerged branch; read it from there.
    import gitinfo
    branch_info = {}
    if gitinfo.is_repo(spec.root) == 0 and gitinfo.has_commits(spec.root):
        default = gitinfo.default_branch(spec.root)
        if default:
            branch_info = {b.epic_id: b for b in gitinfo.unmerged_epic_branches(spec, default)}
    if not rows:
        out.append("- no master index yet")
    for r in rows:
        bi = branch_info.get(r.epic_id)
        extra = f" (on {bi.branch}: {bi.global_status or '?'}, not merged)" if bi and bi.global_status != r.global_status else ""
        out.append(f"- {r.epic_id} ({r.type}) {r.global_status}{extra} — {r.title}")
    running = [bi for bi in branch_info.values() if bi.global_status == "IN_PROGRESS"]
    active = spec.active_epic()
    active_id = running[0].epic_id if running else (active.epic_id if active else None)
    out.append(f"- active epic: {active_id or 'none'}" + (f" (progress read from {running[0].branch})" if running else ""))
    blocked = []
    for epic_id, plan in plans.items():
        bi = branch_info.get(epic_id)
        sf = bi.status_file if bi and bi.status_file else spec.status_file(plan)
        if not sf:
            continue
        for t in sf.all_tasks():
            if t.status == "BLOCKED":
                blocked.append(f"{epic_id} {t.id} ({t.name})")
        if epic_id == active_id:
            for ph in sf.phases:
                open_tasks = [t for t in ph.tasks if t.status != "COMPLETE"]
                state = "all tasks COMPLETE" if not open_tasks else ", ".join(f"{t.id} {t.status}" for t in open_tasks)
                out.append(f"  - {ph.id} {ph.status} | checkpoint {ph.checkpoint_id} {ph.checkpoint} | {state}")
    out.append(f"- blocked tasks: {', '.join(blocked) if blocked else 'none'}")

    # --- git ----------------------------------------------------------------
    out.append("")
    out.append("## Git")
    rc, _ = git(spec, "rev-parse", "--is-inside-work-tree")
    if rc != 0:
        out.append("- not a git repository" if rc != 127 else "- git not available")
    else:
        _, branch = git(spec, "branch", "--show-current")
        default = "main" if git(spec, "rev-parse", "--verify", "--quiet", "main")[0] == 0 else \
                  ("master" if git(spec, "rev-parse", "--verify", "--quiet", "master")[0] == 0 else "")
        out.append(f"- current branch: {branch or '(detached)'}")
        out.append(f"- default branch: {default or 'unknown (no main/master)'}")
        if active_id and active_id in plans:
            exp = plans[active_id].expected_branch
            out.append(f"- expected branch for active epic: {exp} ({'MATCH' if branch == exp else 'different'})")
        _, dirty = git(spec, "status", "--porcelain")
        out.append(f"- uncommitted changes: {len(dirty.splitlines()) if dirty else 0}")
        for line in dirty.splitlines()[:15]:
            out.append(f"    {line}")
        if default:
            import gitinfo
            done = [f"{b.epic_id} ({b.branch})" for b in gitinfo.unmerged_epic_branches(spec, default) if b.global_status == "COMPLETE"]
            out.append(f"- COMPLETE epics not merged into {default} (status read from the epic branch): {', '.join(done) if done else 'none'}")
            rc, upstream = git(spec, "rev-parse", "--abbrev-ref", f"{default}@{{upstream}}")
            if rc == 0 and upstream:
                _, ahead = git(spec, "rev-list", "--count", f"{upstream}..{default}")
                out.append(f"- unpushed commits on {default}: {ahead or 0}")
            else:
                out.append(f"- unpushed commits on {default}: no upstream configured")

    # --- intakes ------------------------------------------------------------
    out.append("")
    out.append("## Open intakes")
    found = False
    from model import FULL_TRACK_NEXT
    for ev in spec.evolutions():
        st = ev.status.split()[0] if ev.status else "UNKNOWN"
        tr = ev.track.split()[0] if ev.track else "–"
        if st == "PLANNED":
            continue
        found = True
        if tr == "full" and st in FULL_TRACK_NEXT:
            nxt = f"/{FULL_TRACK_NEXT[st]} {ev.id}"
        elif tr in ("–", "-"):
            nxt = f"/07-evolve {ev.id} (triage)"
        else:
            nxt = f"/07-evolve {ev.id} (fast track)"
        out.append(f"- evolutions/{ev.folder}: {st}, track {tr} → next: {nxt}")
    for folder, main, open_states in (("bugs", "description.md", ("OPEN", "ANALYZED")),):
        base = spec.dir / folder
        if not base.is_dir():
            continue
        for d in sorted(p for p in base.iterdir() if p.is_dir()):
            st = intake_status(d / main)
            if st.split()[0] in open_states or st == "UNKNOWN":
                found = True
                out.append(f"- {folder}/{d.name}: {st}")
    if not found:
        out.append("- none")

    print("\n".join(out))
    return 0
