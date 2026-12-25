"""Reading and parsing of the spec files (formats defined by the SDD guides)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

# ---------------------------------------------------------------------------
# Vocabulary (keep in sync with the guides)
# ---------------------------------------------------------------------------

EPIC_STATUSES = {"NOT_STARTED", "IN_PROGRESS", "COMPLETE", "BLOCKED"}
CHECKPOINT_STATUSES = ("APPROVED WITH NOTES", "APPROVED", "PENDING")  # longest first
EPIC_TYPES = {"initial", "evolution", "bugfix"}
CONSTRAINT_AREAS = {"ARCH", "STACK", "STRUCT", "SEC", "PERF", "CODE", "TEST"}
GLOBAL_CONSTRAINT_AREAS = {"STRUCT", "SEC", "CODE", "TEST"}
BUILD_PURPOSES = ["Build", "Unit tests", "Full verification", "Lint / format check", "Run locally"]

ID_RE = re.compile(r"\b(REQ|AC|DEV|EXT)-\d{3}\b|\bC-[A-Z]+-\d{3}\b")
ENTRY_HEADING_RE = re.compile(r"^(#{2,6})\s+((?:REQ|AC|DEV|EXT)-\d{3})\b\s*[—:–-]?\s*(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
FIELD_RE = re.compile(r"^\s*-\s+\*\*(.+?):\*\*\s*(.*)$")
CONSTRAINT_RE = re.compile(r"^-\s+\*\*(C-([A-Z]+)-(\d{3}))\*\*\s*(.*)$")
CONSTRAINT_LEVEL_RE = re.compile(r"\((MUST|SHOULD)\)")
TABLE_ROW_RE = re.compile(r"^\s*\|(.+)\|\s*$")
PLAN_NAME_RE = re.compile(r"^(epic-(\d{2}))-([a-z0-9]+(?:-[a-z0-9]+)*)\.yaml$")


def find_root(explicit: str | None) -> Path | None:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates.append(Path.cwd())
    candidates.append(Path(__file__).resolve().parents[3])
    for start in candidates:
        for p in [start, *start.parents]:
            if (p / "spec").is_dir():
                return p
    return None


def read_text(path: Path) -> str | None:
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def split_ids(value: str) -> list[str]:
    """Extract all spec IDs from a field value ('–' / '-' / 'none' yield [])."""
    return [m.group(0) for m in ID_RE.finditer(value or "")]


def table_cells(line: str) -> list[str] | None:
    m = TABLE_ROW_RE.match(line)
    if not m:
        return None
    cells = [c.strip() for c in m.group(1).split("|")]
    if all(re.fullmatch(r":?-{2,}:?", c) or c == "" for c in cells):
        return None  # separator row
    return cells


# ---------------------------------------------------------------------------
# Markdown entries (REQ, AC, DEV, EXT)
# ---------------------------------------------------------------------------

@dataclass
class Entry:
    id: str
    title: str
    file: str
    line: int
    text: str
    fields: dict[str, str] = field(default_factory=dict)

    @property
    def status(self) -> str:
        return self.fields.get("Status", "").strip()

    @property
    def supersedes(self) -> list[str]:
        return split_ids(self.fields.get("Supersedes", ""))


def parse_entries(text: str, rel: str) -> list[Entry]:
    lines = text.splitlines()
    entries: list[Entry] = []
    i = 0
    while i < len(lines):
        m = ENTRY_HEADING_RE.match(lines[i])
        if not m:
            i += 1
            continue
        level = len(m.group(1))
        start = i
        j = i + 1
        while j < len(lines):
            h = HEADING_RE.match(lines[j])
            if h and len(h.group(1)) <= level:
                break
            j += 1
        body = lines[start:j]
        while body and body[-1].strip() in ("", "---"):
            body.pop()
        fields: dict[str, str] = {}
        for bl in body[1:]:
            fm = FIELD_RE.match(bl)
            if fm and fm.group(1) not in fields:
                fields[fm.group(1).strip()] = fm.group(2).strip()
        entries.append(Entry(m.group(2), m.group(3).strip(), rel, start + 1, "\n".join(body), fields))
        i = j
    return entries


def sections(text: str, level: int = 2) -> list[tuple[str, int, str]]:
    """Return (title, line_no, body) for headings of exactly `level`."""
    lines = text.splitlines()
    result = []
    current = None
    buf: list[str] = []
    for n, line in enumerate(lines, 1):
        h = HEADING_RE.match(line)
        if h and len(h.group(1)) <= level:
            if current:
                result.append((current[0], current[1], "\n".join(buf)))
            current = (h.group(2).strip(), n) if len(h.group(1)) == level else None
            buf = []
        elif current:
            buf.append(line)
    if current:
        result.append((current[0], current[1], "\n".join(buf)))
    return result


def find_section(text: str, keyword: str, level: int = 2) -> str | None:
    for title, _, body in sections(text, level):
        if keyword.lower() in title.lower():
            return body
    return None


# ---------------------------------------------------------------------------
# Constraints
# ---------------------------------------------------------------------------

@dataclass
class Constraint:
    id: str
    area: str
    level: str
    deprecated: bool
    file: str
    line: int
    text: str
    has_rationale: bool
    has_verify: bool


def parse_constraints(text: str, rel: str) -> list[Constraint]:
    lines = text.splitlines()
    result = []
    i = 0
    while i < len(lines):
        m = CONSTRAINT_RE.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and (lines[j].startswith((" ", "\t")) or lines[j].strip() == ""):
            if lines[j].strip() == "" and (j + 1 >= len(lines) or not lines[j + 1].startswith((" ", "\t"))):
                break
            j += 1
        block = lines[i:j]
        rest = m.group(4)
        lvl = CONSTRAINT_LEVEL_RE.search(rest)
        joined = "\n".join(block)
        result.append(Constraint(
            id=m.group(1),
            area=m.group(2),
            level=lvl.group(1) if lvl else "",
            deprecated="DEPRECATED" in rest,
            file=rel,
            line=i + 1,
            text=joined.rstrip(),
            has_rationale=bool(re.search(r"\*Rationale:\*", joined)),
            has_verify=bool(re.search(r"\*Verify:\*", joined)),
        ))
        i = j
    return result


def parse_build_commands(text: str) -> dict[str, str]:
    body = find_section(text, "Build & Test Commands") or ""
    commands: dict[str, str] = {}
    for line in body.splitlines():
        cells = table_cells(line)
        if not cells or len(cells) < 2 or cells[0].lower() == "purpose":
            continue
        commands[cells[0]] = cells[1].strip().strip("`")
    return commands


# ---------------------------------------------------------------------------
# Epics: plans, status files, master index
# ---------------------------------------------------------------------------

@dataclass
class Plan:
    path: Path
    rel: str
    key: str          # epic-NN-slug
    epic_id: str      # epic-NN
    number: str       # NN
    slug: str
    data: dict | None
    error: str | None = None

    @property
    def expected_branch(self) -> str:
        return f"epic/{self.number}-{self.slug}"

    def tasks(self) -> list[tuple[dict, dict]]:
        out = []
        for ph in (self.data or {}).get("phases") or []:
            if isinstance(ph, dict):
                for t in ph.get("tasks") or []:
                    if isinstance(t, dict):
                        out.append((ph, t))
        return out


@dataclass
class StatusTask:
    id: str
    name: str
    status: str
    line: int


@dataclass
class StatusPhase:
    id: str
    name: str
    line: int
    status: str = ""
    checkpoint_id: str = ""
    checkpoint: str = ""
    tasks: list[StatusTask] = field(default_factory=list)


@dataclass
class StatusFile:
    rel: str
    header: dict[str, str]
    phases: list[StatusPhase]

    @property
    def global_status(self) -> str:
        return self.header.get("Global Status", "").strip()

    def all_tasks(self) -> list[StatusTask]:
        return [t for p in self.phases for t in p.tasks]


def parse_status_file(text: str, rel: str) -> StatusFile:
    header: dict[str, str] = {}
    phases: list[StatusPhase] = []
    current: StatusPhase | None = None
    in_header = True
    for n, line in enumerate(text.splitlines(), 1):
        h = re.match(r"^##\s+(phase-\d+):\s*(.*)$", line)
        if h:
            in_header = False
            current = StatusPhase(h.group(1), h.group(2).strip(), n)
            phases.append(current)
            continue
        if line.startswith("## "):
            in_header = False
            current = None
            continue
        ps = re.match(r"^\*\*Phase Status:\*\*\s*(\S+)", line)
        if ps and current:
            current.status = ps.group(1)
            continue
        cp = re.match(r"^\*\*Checkpoint\s+(CP-\d{2}-P\d+):\*\*\s*(.*)$", line)
        if cp and current:
            current.checkpoint_id = cp.group(1)
            value = cp.group(2).strip()
            current.checkpoint = next((s for s in CHECKPOINT_STATUSES if value.startswith(s)), value)
            continue
        cells = table_cells(line)
        if not cells:
            continue
        if in_header and len(cells) >= 2 and cells[0] not in ("Field",):
            header[cells[0]] = cells[1]
        elif current is not None and re.fullmatch(r"task-\d+\.\d+", cells[0]) and len(cells) >= 3:
            current.tasks.append(StatusTask(cells[0], cells[1], cells[2], n))
    return StatusFile(rel, header, phases)


@dataclass
class IndexRow:
    epic_id: str
    type: str
    title: str
    plan_link: str
    status_link: str
    depends_on: list[str]
    global_status: str   # read from the Epic's status file (the index has no status column)
    line: int
    columns: int = 6


def parse_master_index(text: str) -> list[IndexRow]:
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        cells = table_cells(line)
        if not cells or not re.fullmatch(r"epic-\d{2}", cells[0]):
            continue
        ncols = len(cells)
        cells = cells + [""] * (6 - len(cells))
        link = lambda c: (re.search(r"\(([^)]+)\)", c) or re.search(r"(.+)", c)).group(1).strip()
        rows.append(IndexRow(
            epic_id=cells[0], type=cells[1], title=cells[2],
            plan_link=link(cells[3]), status_link=link(cells[4]),
            depends_on=re.findall(r"epic-\d{2}", cells[5]),
            global_status="", line=n, columns=ncols,
        ))
    return rows


# ---------------------------------------------------------------------------
# Spec facade
# ---------------------------------------------------------------------------

SPEC_FILES = {
    "proposal": "proposal.md",
    "requirements": "requirements.md",
    "acceptance_criteria": "acceptance_criteria.md",
    "constraints": "constraints.md",
    "deviations": "deviations.md",
    "extensions": "extensions.md",
    "status_review": "status_review.md",
    "master_index": "master_index.md",
}

ENTRY_SOURCES = {
    "REQ": "requirements",
    "AC": "acceptance_criteria",
    "DEV": "deviations",
    "EXT": "extensions",
}


EVOLUTION_STATUSES = ("DRAFT", "CLARIFIED", "SPECIFIED", "CONSTRAINED", "VALIDATED", "APPROVED", "PLANNED")
FULL_TRACK_CHAIN = ("DRAFT", "CLARIFIED", "SPECIFIED", "CONSTRAINED", "VALIDATED", "PLANNED")
FAST_TRACK_CHAIN = ("DRAFT", "CLARIFIED", "APPROVED", "PLANNED")
FULL_TRACK_NEXT = {"DRAFT": "01-clarify", "CLARIFIED": "02-analyze", "SPECIFIED": "03-constrain",
                   "CONSTRAINED": "04-validate", "VALIDATED": "05-generate-plan"}


@dataclass
class Evolution:
    folder: str
    id: str
    rel: str
    has_proposal: bool
    status: str
    track: str
    review_verdict: str | None


class Spec:
    def __init__(self, root: Path):
        self.root = root
        self.dir = root / "spec"
        self._text: dict[str, str | None] = {}
        self._entries: dict[str, list[Entry]] = {}

    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def text(self, key: str) -> str | None:
        if key not in self._text:
            self._text[key] = read_text(self.dir / SPEC_FILES[key])
        return self._text[key]

    def exists(self, key: str) -> bool:
        return self.text(key) is not None

    def entries(self, key: str) -> list[Entry]:
        if key not in self._entries:
            t = self.text(key)
            self._entries[key] = parse_entries(t, f"spec/{SPEC_FILES[key]}") if t else []
        return self._entries[key]

    def entry_map(self, prefix: str) -> dict[str, Entry]:
        return {e.id: e for e in self.entries(ENTRY_SOURCES[prefix]) if e.id.startswith(prefix + "-")}

    def constraints(self) -> list[Constraint]:
        t = self.text("constraints")
        return parse_constraints(t, "spec/constraints.md") if t else []

    def build_commands(self) -> dict[str, str]:
        t = self.text("constraints")
        return parse_build_commands(t) if t else {}

    def verdict(self) -> str | None:
        t = self.text("status_review")
        if t is None:
            return None
        m = re.search(r"^##\s+Verdict:\s*(PASS|FAIL)\b", t, re.M)
        return m.group(1) if m else ""

    # --- evolutions --------------------------------------------------------

    def evolutions(self) -> list["Evolution"]:
        base = self.dir / "evolutions"
        if not base.is_dir():
            return []
        result = []
        for d in sorted(x for x in base.iterdir() if x.is_dir()):
            text = read_text(d / "proposal.md") or ""
            fields = {k: v.strip() for k, v in re.findall(r"^\s*-\s+\*\*([^:*]+):\*\*\s*(.*)$", text, re.M)}
            review = read_text(d / "review.md")
            rv = None
            if review is not None:
                mm = re.search(r"^##\s+Verdict:\s*(PASS|FAIL)\b", review, re.M)
                rv = mm.group(1) if mm else ""
            mnum = re.match(r"^(evolution-\d{3})-", d.name)
            result.append(Evolution(d.name, mnum.group(1) if mnum else "", f"spec/evolutions/{d.name}",
                                    (d / "proposal.md").exists(), fields.get("Status", ""),
                                    fields.get("Track", "–"), rv))
        return result

    # --- epics -------------------------------------------------------------

    def plans(self) -> list[Plan]:
        result = []
        pdir = self.dir / "plans"
        if not pdir.is_dir():
            return result
        for path in sorted(pdir.glob("*.yaml")):
            m = PLAN_NAME_RE.match(path.name)
            key = path.stem
            plan = Plan(path, self.rel(path), key,
                        m.group(1) if m else key[:7], m.group(2) if m else "", m.group(3) if m else "", None)
            if not m:
                plan.error = "file name does not match epic-NN-<slug>.yaml"
            try:
                data = yaml.safe_load(path.read_text(encoding="utf-8"))
                plan.data = data if isinstance(data, dict) else None
                if plan.data is None:
                    plan.error = plan.error or "YAML root is not a mapping"
            except yaml.YAMLError as exc:
                plan.error = f"invalid YAML: {exc}".splitlines()[0]
            result.append(plan)
        return result

    def plan(self, epic_id: str) -> Plan | None:
        return next((p for p in self.plans() if p.epic_id == epic_id), None)

    def status_file(self, plan: Plan) -> StatusFile | None:
        path = self.dir / "status" / f"{plan.key}.md"
        t = read_text(path)
        return parse_status_file(t, self.rel(path)) if t is not None else None

    def index(self) -> list[IndexRow]:
        t = self.text("master_index")
        rows = parse_master_index(t) if t else []
        for r in rows:
            plan = self.plan(r.epic_id)
            sf = self.status_file(plan) if plan else None
            r.global_status = sf.global_status if sf else ""
        return rows

    def active_epic(self) -> IndexRow | None:
        rows = self.index()
        in_progress = [r for r in rows if r.global_status == "IN_PROGRESS"]
        if in_progress:
            return sorted(in_progress, key=lambda r: r.epic_id)[0]
        done = {r.epic_id for r in rows if r.global_status == "COMPLETE"}
        for r in sorted(rows, key=lambda r: r.epic_id):
            if r.global_status == "NOT_STARTED" and all(d in done for d in r.depends_on):
                return r
        return None

    # --- lookup ------------------------------------------------------------

    def find(self, any_id: str):
        """Return an Entry or Constraint for an ID, or None."""
        if any_id.startswith("C-"):
            return next((c for c in self.constraints() if c.id == any_id), None)
        prefix = any_id.split("-")[0]
        if prefix in ENTRY_SOURCES:
            return self.entry_map(prefix).get(any_id)
        return None

    def superseded_by(self, entry_id: str) -> list[str]:
        prefix = entry_id.split("-")[0]
        if prefix not in ENTRY_SOURCES:
            return []
        return [e.id for e in self.entry_map(prefix).values() if entry_id in e.supersedes]

    def current_version(self, entry_id: str, _seen: set | None = None) -> list[str]:
        """Follow Supersedes chains to the current (non-superseded) entries."""
        seen = _seen or set()
        if entry_id in seen:
            return []
        seen.add(entry_id)
        successors = self.superseded_by(entry_id)
        if not successors:
            return [entry_id]
        out = []
        for s in successors:
            out.extend(self.current_version(s, seen))
        return out
