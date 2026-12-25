"""spec-tools show — print complete spec entries by ID, following Supersedes chains."""

from __future__ import annotations

import re

from model import Spec

VALID_ID = re.compile(r"^(REQ|AC|DEV|EXT)-\d{3}$|^C-[A-Z]+-\d{3}$")


def render(spec: Spec, any_id: str, printed: set[str]) -> list[str]:
    out: list[str] = []
    if any_id in printed:
        return out
    printed.add(any_id)
    item = spec.find(any_id)
    if item is None:
        out.append(f"=== {any_id}: NOT FOUND\n")
        return out
    out.append(f"=== {any_id} ({item.file}:{item.line})")
    out.append(item.text)
    out.append("")
    if not any_id.startswith("C-"):
        current = [c for c in spec.current_version(any_id) if c != any_id]
        if current:
            out.append(f"--- {any_id} is superseded by: {', '.join(current)}\n")
            for c in current:
                out.extend(render(spec, c, printed))
    return out


def run(spec: Spec, ids: list[str]) -> int:
    missing = False
    printed: set[str] = set()
    for raw in ids:
        any_id = raw.strip().strip(",").upper()
        if not VALID_ID.match(any_id):
            print(f"=== {raw}: not a valid ID (expected REQ-NNN, AC-NNN, DEV-NNN, EXT-NNN or C-AREA-NNN)\n")
            missing = True
            continue
        lines = render(spec, any_id, printed)
        if lines and "NOT FOUND" in lines[0]:
            missing = True
        print("\n".join(lines))
    return 1 if missing else 0
