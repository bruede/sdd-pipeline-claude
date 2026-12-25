"""spec-tools lint — deterministic format and consistency checks for spec/."""

from __future__ import annotations

import re

from model import (
    BUILD_PURPOSES, CHECKPOINT_STATUSES, CONSTRAINT_AREAS, EPIC_STATUSES, EPIC_TYPES,
    Spec, find_section, sections, split_ids,
)

VAGUE_WORDS = [
    "fast", "quickly", "user-friendly", "appropriate", "appropriately", "correctly", "properly",
    "reasonable", "efficient", "efficiently", "robust", "intuitive", "seamless", "as expected",
]

REQ_SECTIONS = [
    "Context & Goal", "Users & Actors", "Glossary", "Functional Requirements",
    "Non-Functional Requirements", "Out of Scope", "Known Technical Preferences",
    "Open Assumptions", "Clarification Log",
]
CONSTRAINT_SECTIONS = [
    "Architecture", "Tech Stack", "Build & Test Commands", "Project Structure", "Security",
    "Performance", "Coding Rules", "Testing Strategy", "Out of Scope", "Decision Log",
]
PLAN_KEYS = ["epic_id", "title", "type", "branch", "source", "description", "depends_on_epics", "spec_refs", "phases"]
SPEC_REF_KEYS = ["requirements", "acceptance_criteria", "constraints", "deviations"]
PHASE_KEYS = ["id", "name", "goal", "tasks", "checkpoint"]
TASK_KEYS = ["id", "name", "description", "files", "covers", "constraints", "depends_on", "validation"]
FILE_KEYS = ["create", "modify", "delete"]


class Report:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, msg: str):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where: str, msg: str):
        self.warnings.append(f"{where}: {msg}")


def _loc(entry) -> str:
    return f"{entry.file}:{entry.line} {entry.id}"


def _check_sequence(rep: Report, entries, prefix: str, file: str):
    seen = {}
    for e in entries:
        if e.id in seen:
            rep.error(f"{file}:{e.line}", f"duplicate ID {e.id} (first at line {seen[e.id]})")
        seen.setdefault(e.id, e.line)
    numbers = sorted({int(i.split("-")[-1]) for i in seen})
    if numbers and numbers != list(range(1, numbers[-1] + 1)):
        missing = sorted(set(range(1, numbers[-1] + 1)) - set(numbers))
        rep.warn(file, f"{prefix} numbering has gaps: missing {', '.join(f'{prefix}-{n:03d}' for n in missing[:10])}")


def _require_fields(rep: Report, e, spec_: dict[str, set | None]):
    for name, allowed in spec_.items():
        value = e.fields.get(name)
        if value is None or value == "":
            rep.error(_loc(e), f"missing field '{name}'")
        elif allowed is not None:
            first = value.split()[0].strip(",") if value.split() else ""
            if first not in allowed:
                rep.error(_loc(e), f"invalid {name} '{value}' (allowed: {', '.join(sorted(allowed))})")


def _check_supersedes(rep: Report, e, known: set[str]):
    for ref in e.supersedes:
        if ref not in known:
            rep.error(_loc(e), f"Supersedes references unknown ID {ref}")


def _check_sections(rep: Report, text: str, required: list[str], file: str):
    titles = [t.lower() for t, _, _ in sections(text, 2)]
    for name in required:
        if not any(name.lower() in t for t in titles):
            rep.error(file, f"missing mandatory section '## … {name}'")


# ---------------------------------------------------------------------------

def check_requirements(spec: Spec, rep: Report):
    text = spec.text("requirements")
    if text is None:
        return
    f = "spec/requirements.md"
    _check_sections(rep, text, REQ_SECTIONS, f)
    reqs = [e for e in spec.entries("requirements") if e.id.startswith("REQ-")]
    if not reqs:
        rep.error(f, "no REQ-NNN entries found")
    _check_sequence(rep, reqs, "REQ", f)
    known = {e.id for e in reqs}
    for e in reqs:
        _require_fields(rep, e, {
            "Priority": {"MUST", "SHOULD", "COULD"},
            "Source": None,
            "Status": {"ACTIVE", "DEPRECATED"},
            "Supersedes": None,
        })
        _check_supersedes(rep, e, known)
    open_assumptions = find_section(text, "Open Assumptions")
    if open_assumptions is not None:
        content = [l for l in open_assumptions.splitlines()
                   if l.strip() and not l.strip().startswith(("Assumptions that", ">")) and l.strip().lower() not in ("none", "none.", "*none.*", "_none._")]
        unaccepted = [l for l in content if "accepted by user" not in l.lower()]
        if unaccepted:
            rep.warn(f, f"Open Assumptions: {len(unaccepted)} entr(y/ies) not marked '— accepted by user (Q<n>)' — blocks 02-analyze and 04-validate")


def check_acceptance_criteria(spec: Spec, rep: Report):
    text = spec.text("acceptance_criteria")
    if text is None:
        return
    f = "spec/acceptance_criteria.md"
    acs = [e for e in spec.entries("acceptance_criteria") if e.id.startswith("AC-")]
    if not acs:
        rep.error(f, "no AC-NNN entries found")
    _check_sequence(rep, acs, "AC", f)
    reqs = spec.entry_map("REQ")
    known = {e.id for e in acs}
    for e in acs:
        _require_fields(rep, e, {
            "Type": {"HAPPY", "ERROR", "EDGE"},
            "Covers": None,
            "Test level": {"unit", "integration", "e2e"},
            "Status": {"ACTIVE", "DEPRECATED"},
            "Supersedes": None,
        })
        _check_supersedes(rep, e, known)
        covers = split_ids(e.fields.get("Covers", ""))
        if e.fields.get("Covers") and not covers:
            rep.error(_loc(e), "Covers contains no REQ ID")
        for r in covers:
            if r not in reqs:
                rep.error(_loc(e), f"Covers references unknown requirement {r}")
        body = e.text.splitlines()
        pos = {}
        for n, line in enumerate(body):
            for kw in ("WHEN", "THEN", "SHALL"):
                if re.match(rf"^\s*{kw}\b", line) and kw not in pos:
                    pos[kw] = n
        if len(pos) < 3:
            rep.error(_loc(e), "missing WHEN / THEN / SHALL lines")
        elif not pos["WHEN"] < pos["THEN"] < pos["SHALL"]:
            rep.error(_loc(e), "WHEN / THEN / SHALL are not in this order")
        else:
            shall = " ".join(body[pos["SHALL"]:]).lower()
            hits = [w for w in VAGUE_WORDS if re.search(rf"\b{re.escape(w)}\b", shall)]
            if hits:
                rep.warn(_loc(e), f"vague wording in SHALL: {', '.join(hits)}")
            if re.search(r"\b(should|may|might|will|can)\b", body[pos["SHALL"]].lower().replace("shall", "", 1)):
                rep.warn(_loc(e), "SHALL line contains should/may/might/will/can")
    # coverage
    active_acs = [e for e in acs if e.status == "ACTIVE"]
    evo_status = {ev.id: (ev.status.split()[0] if ev.status else "") for ev in spec.evolutions() if ev.id}
    for rid, r in reqs.items():
        if r.status != "ACTIVE":
            continue
        covering = [a for a in active_acs if rid in split_ids(a.fields.get("Covers", ""))]
        if not covering:
            evo = re.search(r"evolution-\d{3}", r.fields.get("Source", ""))
            if evo and evo_status.get(evo.group(0)) in ("DRAFT", "CLARIFIED"):
                rep.warn(f"spec/requirements.md:{r.line} {rid}",
                         f"not yet covered by an acceptance criterion ({evo.group(0)} is {evo_status[evo.group(0)]}; next: 02-analyze)")
            else:
                rep.error(f"spec/requirements.md:{r.line} {rid}", "ACTIVE requirement is not covered by any ACTIVE acceptance criterion")
            continue
        types = {a.fields.get("Type", "").split()[0] for a in covering if a.fields.get("Type")}
        for needed in ("HAPPY", "ERROR"):
            if needed not in types:
                rep.warn(f"spec/requirements.md:{r.line} {rid}", f"no {needed} acceptance criterion")
    if find_section(text, "Coverage Matrix") is None:
        rep.error(f, "missing '## Coverage Matrix' section")


def check_constraints(spec: Spec, rep: Report):
    text = spec.text("constraints")
    if text is None:
        return
    f = "spec/constraints.md"
    _check_sections(rep, text, CONSTRAINT_SECTIONS, f)
    seen = {}
    for c in spec.constraints():
        where = f"{f}:{c.line} {c.id}"
        if c.id in seen:
            rep.error(where, f"duplicate constraint ID (first at line {seen[c.id]})")
        seen.setdefault(c.id, c.line)
        if c.area not in CONSTRAINT_AREAS:
            rep.error(where, f"unknown area '{c.area}' (allowed: {', '.join(sorted(CONSTRAINT_AREAS))})")
        if not c.level:
            rep.error(where, "missing level (MUST) or (SHOULD)")
        if not c.has_rationale:
            rep.error(where, "missing '*Rationale:*' line")
        if not c.has_verify:
            rep.error(where, "missing '*Verify:*' line")
    if not seen:
        rep.error(f, "no C-<AREA>-NNN constraints found")
    cmds = spec.build_commands()
    for purpose in BUILD_PURPOSES:
        value = cmds.get(purpose)
        if value is None:
            rep.error(f, f"Build & Test Commands: missing row '{purpose}'")
        elif value == "" or re.fullmatch(r"\s*(TBD|TODO|tbd|todo)\.?\s*", value) or re.match(r"^e\.g\.", value, re.I):
            rep.error(f, f"Build & Test Commands: '{purpose}' has no real command ('{value}')")
    if cmds.get("Unit tests") in ("–", "-"):
        rep.error(f, "Build & Test Commands: 'Unit tests' must not be '–'")


def check_deviations(spec: Spec, rep: Report):
    text = spec.text("deviations")
    if text is None:
        if spec.exists("requirements"):
            rep.error("spec/deviations.md", "missing (01-clarify always creates it)")
        return
    devs = [e for e in spec.entries("deviations") if e.id.startswith("DEV-")]
    _check_sequence(rep, devs, "DEV", "spec/deviations.md")
    for e in devs:
        _require_fields(rep, e, {
            "Kind": {"PROPOSAL", "CONSTRAINT"},
            "Status": {"ACTIVE", "REVOKED"},
            "Date": None,
            "Source": None,
            "Affects": None,
        })
        if not re.search(r"\*\*Now:\*\*", e.text):
            rep.error(_loc(e), "missing '**Now:**' block")
        if not re.search(r"\*\*Reason:\*\*", e.text):
            rep.error(_loc(e), "missing '**Reason:**' block")


def check_extensions(spec: Spec, rep: Report):
    text = spec.text("extensions")
    if text is None:
        if spec.exists("requirements"):
            rep.error("spec/extensions.md", "missing (01-clarify always creates it)")
        return
    exts = [e for e in spec.entries("extensions") if e.id.startswith("EXT-")]
    _check_sequence(rep, exts, "EXT", "spec/extensions.md")
    for e in exts:
        _require_fields(rep, e, {
            "Status": {"DEFERRED", "PROMOTED", "REJECTED"},
            "Date": None,
            "Source": None,
            "Promoted to": None,
        })
    # ID-level leak check: deferred/rejected extensions must not be referenced by ACs/constraints/plans
    blocked = {e.id for e in exts if e.status.split()[0:1] and e.status.split()[0] in ("DEFERRED", "REJECTED")}
    if not blocked:
        return
    for key, fname in (("acceptance_criteria", "spec/acceptance_criteria.md"), ("constraints", "spec/constraints.md")):
        t = spec.text(key) or ""
        for ext_id in blocked:
            if ext_id in t:
                rep.error(fname, f"references {ext_id}, which is not in scope (DEFERRED/REJECTED)")
    for plan in spec.plans():
        raw = plan.path.read_text(encoding="utf-8")
        for ext_id in blocked:
            if ext_id in raw:
                rep.error(plan.rel, f"references {ext_id}, which is not in scope (DEFERRED/REJECTED)")


def check_status_review(spec: Spec, rep: Report):
    v = spec.verdict()
    if v is None:
        return
    if v == "":
        rep.error("spec/status_review.md", "missing '## Verdict: PASS' or '## Verdict: FAIL' line")


# ---------------------------------------------------------------------------

def _id_list(rep: Report, where: str, value, name: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        rep.error(where, f"'{name}' must be a list of strings")
        return []
    return value


def check_plans(spec: Spec, rep: Report):
    plans = spec.plans()
    index = {r.epic_id: r for r in spec.index()}
    reqs, acs, devs = spec.entry_map("REQ"), spec.entry_map("AC"), spec.entry_map("DEV")
    cons = {c.id for c in spec.constraints()}
    ids_seen = {}
    for plan in plans:
        f = plan.rel
        if plan.error:
            rep.error(f, plan.error)
        d = plan.data
        if d is None:
            continue
        if plan.epic_id in ids_seen:
            rep.error(f, f"Epic ID {plan.epic_id} used by more than one plan ({ids_seen[plan.epic_id]})")
        ids_seen.setdefault(plan.epic_id, f)
        for k in PLAN_KEYS:
            if k not in d:
                rep.error(f, f"missing top-level key '{k}'")
        for k in d:
            if k not in PLAN_KEYS:
                rep.error(f, f"unknown top-level key '{k}'")
        if d.get("epic_id") != plan.epic_id:
            rep.error(f, f"epic_id '{d.get('epic_id')}' does not match file name ({plan.epic_id})")
        if d.get("type") not in EPIC_TYPES:
            rep.error(f, f"invalid type '{d.get('type')}' (allowed: {', '.join(sorted(EPIC_TYPES))})")
        if d.get("type") == "bugfix" and not plan.slug.startswith("bugfix-"):
            rep.error(f, "bugfix Epic slug must start with 'bugfix-'")
        if d.get("branch") != plan.expected_branch:
            rep.error(f, f"branch '{d.get('branch')}' must be '{plan.expected_branch}'")
        for dep in _id_list(rep, f, d.get("depends_on_epics"), "depends_on_epics"):
            if index and dep not in index:
                rep.error(f, f"depends_on_epics references unknown Epic {dep}")

        refs = d.get("spec_refs") if isinstance(d.get("spec_refs"), dict) else {}
        if not isinstance(d.get("spec_refs"), dict):
            rep.error(f, "'spec_refs' must be a mapping")
        for k in SPEC_REF_KEYS:
            if k not in refs:
                rep.error(f, f"spec_refs: missing key '{k}'")
        for k in refs:
            if k not in SPEC_REF_KEYS:
                rep.error(f, f"spec_refs: unknown key '{k}'")
        for rid in _id_list(rep, f, refs.get("requirements"), "spec_refs.requirements"):
            if rid not in reqs:
                rep.error(f, f"spec_refs.requirements: unknown {rid}")
        ref_acs = _id_list(rep, f, refs.get("acceptance_criteria"), "spec_refs.acceptance_criteria")
        for aid in ref_acs:
            if aid not in acs:
                rep.error(f, f"spec_refs.acceptance_criteria: unknown {aid}")
        for rid in list(refs.get("requirements") or []) + ref_acs:
            entry = reqs.get(rid) or acs.get(rid)
            if entry and entry.status == "DEPRECATED" and d.get("epic_id") and \
                    (spec.status_file(plan) is None or spec.status_file(plan).global_status != "COMPLETE"):
                cur = [c for c in spec.current_version(rid) if c != rid]
                rep.warn(f, f"spec_refs: {rid} is DEPRECATED" + (f" (superseded by {', '.join(cur)})" if cur else ""))
        for cid in _id_list(rep, f, refs.get("constraints"), "spec_refs.constraints"):
            if cid not in cons:
                rep.error(f, f"spec_refs.constraints: unknown {cid}")
        for did in _id_list(rep, f, refs.get("deviations"), "spec_refs.deviations"):
            if did not in devs:
                rep.error(f, f"spec_refs.deviations: unknown {did}")

        phases = d.get("phases")
        if not isinstance(phases, list) or not phases:
            rep.error(f, "'phases' must be a non-empty list")
            continue
        if len(phases) > 5:
            rep.error(f, f"{len(phases)} phases (max 5)")
        task_ids: set[str] = set()
        covered: set[str] = set()
        for pi, ph in enumerate(phases, 1):
            pwhere = f"{f} phase-{pi}"
            if not isinstance(ph, dict):
                rep.error(pwhere, "phase must be a mapping")
                continue
            if ph.get("id") != f"phase-{pi}":
                rep.error(pwhere, f"phase id '{ph.get('id')}' must be 'phase-{pi}'")
            for k in PHASE_KEYS:
                if k not in ph:
                    rep.error(pwhere, f"missing key '{k}'")
            for k in ph:
                if k not in PHASE_KEYS:
                    rep.error(pwhere, f"unknown key '{k}'")
            cp = ph.get("checkpoint")
            if isinstance(cp, dict):
                exp = f"CP-{plan.number}-P{pi}"
                if cp.get("id") != exp:
                    rep.error(pwhere, f"checkpoint id '{cp.get('id')}' must be '{exp}'")
                if not isinstance(cp.get("verify"), list) or not cp.get("verify"):
                    rep.error(pwhere, "checkpoint.verify must be a non-empty list")
            elif "checkpoint" in ph:
                rep.error(pwhere, "checkpoint must be a mapping with id and verify")
            tasks = ph.get("tasks")
            if not isinstance(tasks, list) or not tasks:
                rep.error(pwhere, "'tasks' must be a non-empty list")
                continue
            if len(tasks) > 7:
                rep.error(pwhere, f"{len(tasks)} tasks (max 7)")
            for ti, t in enumerate(tasks, 1):
                twhere = f"{f} task-{pi}.{ti}"
                if not isinstance(t, dict):
                    rep.error(twhere, "task must be a mapping")
                    continue
                if t.get("id") != f"task-{pi}.{ti}":
                    rep.error(twhere, f"task id '{t.get('id')}' must be 'task-{pi}.{ti}'")
                task_ids.add(str(t.get("id")))
                for k in TASK_KEYS:
                    if k not in t:
                        rep.error(twhere, f"missing key '{k}'")
                for k in t:
                    if k not in TASK_KEYS:
                        rep.error(twhere, f"unknown key '{k}'")
                files = t.get("files")
                if isinstance(files, dict):
                    for k in FILE_KEYS:
                        if k not in files:
                            rep.error(twhere, f"files: missing key '{k}'")
                        else:
                            _id_list(rep, twhere, files.get(k) or [], f"files.{k}")
                    for k in files:
                        if k not in FILE_KEYS:
                            rep.error(twhere, f"files: unknown key '{k}'")
                    if not any(files.get(k) for k in FILE_KEYS):
                        rep.warn(twhere, "files lists no file at all")
                elif "files" in t:
                    rep.error(twhere, "files must be a mapping with create/modify/delete")
                for aid in _id_list(rep, twhere, t.get("covers"), "covers"):
                    covered.add(aid)
                    if aid not in ref_acs:
                        rep.warn(twhere, f"covers {aid}, which is not in spec_refs.acceptance_criteria")
                for cid in _id_list(rep, twhere, t.get("constraints"), "constraints"):
                    if cid not in cons:
                        rep.error(twhere, f"unknown constraint {cid}")
                val = t.get("validation")
                if not isinstance(val, list) or not val:
                    rep.error(twhere, "validation must be a non-empty list")
                else:
                    for v in val:
                        if isinstance(v, str) and re.search(r"\b(contains|includes)\s+[`'\"]", v):
                            rep.warn(twhere, f"validation checks source text instead of behavior: '{v[:60]}'")
        for ph in phases:
            for t in (ph.get("tasks") or []) if isinstance(ph, dict) else []:
                if isinstance(t, dict):
                    for dep in _id_list(rep, f, t.get("depends_on"), "depends_on"):
                        if dep not in task_ids:
                            rep.error(f"{f} {t.get('id')}", f"depends_on references unknown task {dep}")
        for aid in ref_acs:
            if aid not in covered:
                rep.error(f, f"{aid} is in spec_refs but not covered by any task")


def check_status_files(spec: Spec, rep: Report):
    for plan in spec.plans():
        sf = spec.status_file(plan)
        expected = f"spec/status/{plan.key}.md"
        if sf is None:
            rep.error(plan.rel, f"missing status file {expected}")
            continue
        f = sf.rel
        for k in ("Global Status", "Type", "Branch", "Plan", "Depends on", "Started", "Completed"):
            if k not in sf.header:
                rep.error(f, f"header table: missing field '{k}'")
        if sf.global_status and sf.global_status not in EPIC_STATUSES:
            rep.error(f, f"invalid Global Status '{sf.global_status}'")
        if plan.data is None:
            continue
        plan_tasks = {str(t.get("id")): t for _, t in plan.tasks()}
        status_tasks = {t.id: t for t in sf.all_tasks()}
        for tid in plan_tasks:
            if tid not in status_tasks:
                rep.error(f, f"task {tid} from the plan is missing")
        for tid, st in status_tasks.items():
            if tid not in plan_tasks:
                rep.error(f"{f}:{st.line}", f"task {tid} is not in the plan")
            if st.status not in EPIC_STATUSES:
                rep.error(f"{f}:{st.line}", f"invalid task status '{st.status}'")
        in_progress = [t.id for t in status_tasks.values() if t.status == "IN_PROGRESS"]
        if len(in_progress) > 1:
            rep.error(f, f"more than one task IN_PROGRESS: {', '.join(in_progress)}")
        plan_phases = [p.get("id") for p in plan.data.get("phases") or [] if isinstance(p, dict)]
        status_phases = {p.id: p for p in sf.phases}
        for pid in plan_phases:
            sp = status_phases.get(pid)
            if sp is None:
                rep.error(f, f"phase section '## {pid}: …' is missing")
                continue
            if sp.status not in EPIC_STATUSES:
                rep.error(f"{f}:{sp.line}", f"invalid Phase Status '{sp.status}'")
            if not sp.checkpoint_id:
                rep.error(f"{f}:{sp.line}", f"missing checkpoint line for {pid}")
            elif sp.checkpoint not in CHECKPOINT_STATUSES:
                rep.error(f"{f}:{sp.line}", f"invalid checkpoint value '{sp.checkpoint}'")
            if sp.status == "COMPLETE" and sp.checkpoint == "PENDING":
                rep.error(f"{f}:{sp.line}", f"{pid} is COMPLETE but its checkpoint is still PENDING")
        if sf.global_status == "COMPLETE" and any(t.status != "COMPLETE" for t in status_tasks.values()):
            rep.error(f, "Epic is COMPLETE but not all tasks are COMPLETE")


def check_master_index(spec: Spec, rep: Report):
    text = spec.text("master_index")
    plans = spec.plans()
    if text is None:
        if plans:
            rep.error("spec/master_index.md", "missing, but plans exist")
        return
    f = "spec/master_index.md"
    rows = spec.index()
    by_id = {}
    for r in rows:
        where = f"{f}:{r.line} {r.epic_id}"
        if r.epic_id in by_id:
            rep.error(where, "duplicate row")
        by_id[r.epic_id] = r
        if r.columns != 6:
            rep.error(where, f"row has {r.columns} columns, expected 6 (Epic ID | Type | Title | Plan | Status file | Depends on) — status values live only in the status files")
        if r.type not in EPIC_TYPES:
            rep.error(where, f"invalid Type '{r.type}'")
        plan = next((p for p in plans if p.epic_id == r.epic_id), None)
        if plan is None:
            rep.error(where, "no plan file for this Epic")
            continue
        if r.plan_link != f"plans/{plan.key}.yaml":
            rep.error(where, f"plan link '{r.plan_link}' must be 'plans/{plan.key}.yaml'")
        if r.status_link != f"status/{plan.key}.md":
            rep.error(where, f"status link '{r.status_link}' must be 'status/{plan.key}.md'")
        if plan.data and plan.data.get("type") != r.type:
            rep.error(where, f"Type '{r.type}' differs from plan type '{plan.data.get('type')}'")
        for dep in r.depends_on:
            if dep not in [x.epic_id for x in rows]:
                rep.error(where, f"depends on unknown Epic {dep}")
    for p in plans:
        if p.epic_id not in by_id:
            rep.error(f, f"{p.epic_id} ({p.rel}) has no row")
    in_progress = [r.epic_id for r in rows if r.global_status == "IN_PROGRESS"]
    if len(in_progress) > 1:
        rep.error(f, f"more than one Epic IN_PROGRESS (status files): {', '.join(in_progress)}")
    coverage = find_section(text, "Spec Coverage")
    if coverage is None:
        rep.error(f, "missing '## Spec Coverage' section")
    else:
        for rid, r in spec.entry_map("REQ").items():
            if r.status == "ACTIVE" and rid not in coverage:
                rep.warn(f, f"Spec Coverage: {rid} is not assigned to any Epic")
    if find_section(text, "Dependency Order") is None:
        rep.warn(f, "missing '## Dependency Order' section")


# ---------------------------------------------------------------------------

def check_evolutions(spec: Spec, rep: Report):
    from model import EVOLUTION_STATUSES, FULL_TRACK_CHAIN, FAST_TRACK_CHAIN
    plans = spec.plans()
    for ev in spec.evolutions():
        f = f"{ev.rel}/proposal.md"
        if not ev.id:
            rep.error(ev.rel, "folder name must be evolution-NNN-<topic>")
        if not ev.has_proposal:
            rep.error(ev.rel, "missing proposal.md")
            continue
        status = ev.status.split()[0] if ev.status else ""
        track = ev.track.split()[0] if ev.track else "–"
        if status not in EVOLUTION_STATUSES:
            rep.error(f, f"invalid Status '{ev.status}' (allowed: {', '.join(EVOLUTION_STATUSES)})")
            continue
        if track not in ("–", "-", "fast", "full"):
            rep.error(f, f"invalid Track '{ev.track}' (allowed: –, fast, full)")
            continue
        if track in ("–", "-") and status != "DRAFT":
            rep.error(f, f"Status {status} requires Track fast or full")
        if track == "full" and status not in FULL_TRACK_CHAIN:
            rep.error(f, f"Status {status} is not part of the full track ({' → '.join(FULL_TRACK_CHAIN)})")
        if track == "fast" and status not in FAST_TRACK_CHAIN:
            rep.error(f, f"Status {status} is not part of the fast track ({' → '.join(FAST_TRACK_CHAIN)})")
        needs_pass = status in ("VALIDATED",) or (status == "PLANNED")
        if needs_pass and ev.review_verdict != "PASS":
            rep.error(f, f"Status {status} requires {ev.rel}/review.md with '## Verdict: PASS'")
        if ev.review_verdict == "":
            rep.error(f"{ev.rel}/review.md", "missing '## Verdict: PASS' or '## Verdict: FAIL' line")
        planned = [pl for pl in plans if pl.data and ev.folder in str(pl.data.get("source", ""))]
        if status == "PLANNED" and not planned:
            rep.error(f, "Status PLANNED but no plan has this evolution as source")
        if planned and status != "PLANNED":
            rep.error(f, f"plan {planned[0].rel} references this evolution but Status is {status} (expected PLANNED)")
        for pl in planned:
            if pl.data.get("type") != "evolution":
                rep.error(pl.rel, f"source is {ev.rel} but type is '{pl.data.get('type')}' (expected evolution)")
    known = {ev.id for ev in spec.evolutions() if ev.id}
    for prefix in ("REQ", "AC", "DEV", "EXT"):
        for e in spec.entry_map(prefix).values():
            src = e.fields.get("Source", "")
            for ref in re.findall(r"evolution-\d{3}", src):
                if ref not in known:
                    rep.error(f"{e.file}:{e.line}", f"{e.id}: Source references unknown {ref}")


def run(spec: Spec) -> int:
    rep = Report()
    anything = any(spec.exists(k) for k in ("requirements", "acceptance_criteria", "constraints", "master_index")) or spec.plans()
    if not anything:
        print("spec-tools lint: nothing specified yet (no requirements, criteria, constraints or plans).")
        return 0
    check_requirements(spec, rep)
    check_acceptance_criteria(spec, rep)
    check_constraints(spec, rep)
    check_deviations(spec, rep)
    check_extensions(spec, rep)
    check_status_review(spec, rep)
    check_plans(spec, rep)
    check_status_files(spec, rep)
    check_master_index(spec, rep)
    check_evolutions(spec, rep)

    for e in rep.errors:
        print(f"ERROR  {e}")
    for w in rep.warnings:
        print(f"WARN   {w}")
    print(f"\nspec-tools lint: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")
    return 1 if rep.errors else 0
