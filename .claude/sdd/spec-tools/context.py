"""spec-tools context — compact context pack for implementing one Epic (used by 06-implement)."""

from __future__ import annotations

import re

from model import BUILD_PURPOSES, Spec, find_section


def _section(out: list[str], title: str):
    out.append("")
    out.append(f"## {title}")
    out.append("")


def run(spec: Spec, epic: str) -> int:
    epic = epic.strip().lower()
    if not re.fullmatch(r"epic-\d{2}", epic):
        print(f"spec-tools context: '{epic}' is not an Epic ID (expected epic-NN)")
        return 2
    plan = spec.plan(epic)
    if plan is None or plan.data is None:
        print(f"spec-tools context: no readable plan for {epic} in spec/plans/")
        return 1
    d = plan.data
    refs = d.get("spec_refs") or {}
    sf = spec.status_file(plan)
    out: list[str] = [f"# Context Pack — {epic}: {d.get('title', '')}", ""]
    out.append(f"- **Type:** {d.get('type')}")
    out.append(f"- **Branch:** {d.get('branch')}")
    out.append(f"- **Plan:** {plan.rel}")
    out.append(f"- **Status file:** spec/status/{plan.key}.md")
    out.append(f"- **Global Status:** {sf.global_status if sf else 'status file missing'}")
    out.append(f"- **Source:** {d.get('source')}")
    out.append("")
    out.append(str(d.get("description", "")).strip())

    # progress
    if sf:
        _section(out, "Progress")
        for ph in sf.phases:
            open_tasks = [t for t in ph.tasks if t.status != "COMPLETE"]
            out.append(f"- {ph.id} ({ph.name}): {ph.status} — checkpoint {ph.checkpoint_id} {ph.checkpoint}"
                       + (f" — open: {', '.join(f'{t.id} [{t.status}]' for t in open_tasks)}" if open_tasks else ""))

    # commands
    _section(out, "Build & Test Commands (spec/constraints.md)")
    cmds = spec.build_commands()
    for p in BUILD_PURPOSES:
        out.append(f"- **{p}:** `{cmds.get(p, '— missing —')}`")

    ctext = spec.text("constraints") or ""
    for title in ("Tech Stack", "Project Structure"):
        body = find_section(ctext, title)
        if body:
            _section(out, f"{title} (spec/constraints.md)")
            out.append(body.strip())

    # constraints
    constraints = spec.constraints()
    referenced = set(refs.get("constraints") or [])
    for _, t in plan.tasks():
        referenced.update(t.get("constraints") or [])
    selected = [c for c in constraints if not c.deprecated and (c.id in referenced or c.level == "MUST")]
    _section(out, "Constraints (all active MUST + SHOULD referenced by the plan)")
    out.extend(c.text for c in selected) if selected else out.append("*none*")

    # deviations: referenced + all active CONSTRAINT deviations
    devs = spec.entry_map("DEV")
    dev_ids = list(dict.fromkeys(
        list(refs.get("deviations") or []) +
        [i for i, e in devs.items() if e.status.startswith("ACTIVE") and e.fields.get("Kind", "").startswith("CONSTRAINT")]
    ))
    _section(out, "Deviations (referenced + active CONSTRAINT deviations)")
    if dev_ids:
        for i in dev_ids:
            out.append(devs[i].text if i in devs else f"{i}: NOT FOUND")
            out.append("")
    else:
        out.append("*none*")

    # requirements and acceptance criteria (current versions)
    def emit(prefix: str, ids: list[str], title: str):
        entries = spec.entry_map(prefix)
        _section(out, title)
        if not ids:
            out.append("*none*")
            return
        printed = set()
        for i in ids:
            for cur in spec.current_version(i):
                if cur in printed:
                    continue
                printed.add(cur)
                if cur != i:
                    out.append(f"> {i} is superseded by {cur}")
                out.append(entries[cur].text if cur in entries else f"{cur}: NOT FOUND")
                out.append("")

    emit("REQ", list(refs.get("requirements") or []), "Requirements (spec_refs)")
    emit("AC", list(refs.get("acceptance_criteria") or []), "Acceptance Criteria (spec_refs)")

    print("\n".join(out).rstrip() + "\n")
    return 0
