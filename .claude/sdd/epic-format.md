# Epic Format Guide

Shared reference for all skills that create or update Epic artifacts:

| Skill              | Uses this guide to |
|--------------------|--------------------|
| `05-generate-plan` | create the initial `master_index.md`, plans and status files |
| `07-evolve`        | append an evolution Epic |
| `08-bugfix`        | append a bugfix Epic |
| `06-implement`     | read plans, select the active Epic, update status files (never the index) |

The three artifact types are **machine-read by later phases**. Use exactly the field names, ID formats and status values defined here. Do not add, rename or omit fields.

---

## 1. Naming & IDs

| Item            | Format                         | Example |
|-----------------|--------------------------------|---------|
| Epic ID         | `epic-NN` (2 digits, global, never reused) | `epic-07` |
| Slug            | kebab-case, ≤ 5 words; bugfix slugs start with `bugfix-` | `html-report`, `bugfix-save-button` |
| Plan file       | `spec/plans/epic-NN-<slug>.yaml` | `spec/plans/epic-07-html-report.yaml` |
| Status file     | `spec/status/epic-NN-<slug>.md`  | `spec/status/epic-07-html-report.md` |
| Branch          | `epic/NN-<slug>`                 | `epic/07-html-report`, `epic/08-bugfix-save-button` |
| Phase ID        | `phase-N`                        | `phase-2` |
| Task ID         | `task-N.M` (N = phase number)    | `task-2.3` |
| Checkpoint ID   | `CP-NN-PN`                       | `CP-07-P2` |

Plan file and status file share the same `epic-NN-<slug>`; the branch is derived from it deterministically: `epic-07-html-report` → `epic/07-html-report`. The prefix `epic/` is reserved for pipeline branches; manually created branches use other prefixes.

### Status values (exact spelling, no symbols)

| Applies to        | Allowed values |
|-------------------|----------------|
| Epic, Phase, Task | `NOT_STARTED`, `IN_PROGRESS`, `COMPLETE`, `BLOCKED` |
| Checkpoint        | `PENDING`, `APPROVED`, `APPROVED WITH NOTES` |

---

## 2. Plan File (`spec/plans/epic-NN-<slug>.yaml`)

```yaml
epic_id: epic-07
title: "HTML Simulation Report Generator"
type: initial            # initial | evolution | bugfix
branch: epic/07-html-report
source: spec/evolutions/evolution-003-html-report/proposal.md
                         # initial: spec/requirements.md
                         # evolution: spec/evolutions/evolution-XXX-<topic>/proposal.md
                         # bugfix: bug folder or "chat: <short summary>"
description: |
  2–6 sentences: what this Epic delivers and why. For bugfixes: observable error,
  root cause, chosen fix strategy.
depends_on_epics: [epic-06]   # [] if none

spec_refs:
  requirements: [REQ-024, REQ-025]
  acceptance_criteria: [AC-081, AC-082, AC-083]
  constraints: [C-ARCH-002, C-TEST-001]
  deviations: []              # DEV-xxx entries this Epic relies on

phases:
  - id: phase-1
    name: "Report Data Model"
    goal: "What is demonstrably working after this phase (one sentence)."
    tasks:
      - id: task-1.1
        name: "Create ReportModel records"
        description: |
          What to build and where. Describe behavior, responsibilities,
          public interfaces/signatures. No complete method bodies.
        files:
          create: [src/main/java/com/example/report/ReportModel.java]
          modify: []
          delete: []
        covers: [AC-081]            # acceptance criteria this task implements or tests
        constraints: [C-ARCH-002]   # constraints that specifically apply
        depends_on: []              # task IDs within this Epic
        validation:
          - "AC-081: ReportModelTest#buildsFromSimulationResult passes"
          - "C-ARCH-002: ArchitectureTest passes (report package has no engine dependency)"
      - id: task-1.2
        name: "Unit tests for ReportModel"
        description: |
          ...
        files:
          create: [src/test/java/com/example/report/ReportModelTest.java]
          modify: []
          delete: []
        covers: [AC-081]
        constraints: [C-TEST-001]
        depends_on: [task-1.1]
        validation:
          - "Unit test command from constraints.md passes"
    checkpoint:
      id: CP-07-P1
      verify:
        - "Unit test command from spec/constraints.md § Build & Test Commands passes"
        - "<additional observable check for the user>"
```

### Field rules

| Field | Rule |
|-------|------|
| `files` | Complete list. During `06-implement` only these files may be created/modified/deleted. If another file must change, the agent stops and asks (REVISE). |
| `covers` | Every AC in `spec_refs.acceptance_criteria` appears in `covers` of at least one task. |
| `validation` | Each entry starts with the AC or constraint ID it verifies, or names the test/build command. Validations check **behavior or command results**, never source text (bad: "file contains `x = false`"). |
| `description` | What and where, not a code dump. Signatures and interface snippets are fine; full implementations are not. |
| `checkpoint` | Exactly one per phase, at the end of the phase. |

---

## 3. Planning Rules

1. **Size limits:** max **5 phases** per Epic, max **7 tasks** per phase. Split into multiple Epics if larger.
2. **Every phase ends with a checkpoint** and leaves the build green (test command from `spec/constraints.md` passes).
3. **Tests travel with the code:** unit tests for a component are in the **same phase** as the component. Only cross-component integration tests and architecture tests may form a dedicated final test phase.
4. **Traceability:** every task has ≥1 `validation` entry tied to an AC or constraint ID; every referenced AC is covered.
5. **No new toolchains or dependencies.** A plan never introduces a build tool, language runtime, package manager, test framework or runtime library that is not listed in `spec/constraints.md` § Tech Stack. If one is truly needed, stop and ask the user (`CLAUDE.md` § 2.3); the planning skill records an accepted exception as a `CONSTRAINT` deviation in `spec/deviations.md` before the plan is written.
6. **Use project commands:** all build/test commands come from `spec/constraints.md` § Build & Test Commands (project-local wrappers or pinned tools where the ecosystem has them, e.g. `./mvnw`, `./gradlew`, `npm run …`). Never invent other commands.
7. **Type-specific:**
   - `bugfix`: contains a regression test task that **fails before the fix and passes after it**; the test is written before or together with the fix.
   - `evolution`: contains at least one automated test task for the new behavior.
   - `initial` (first Epic of a new project): phase 1 bootstraps the project including the build wrapper, and its first task creates or modifies `.gitignore` with the stack's build output and dependency folders (e.g. `target/`, `build/`, `node_modules/`, `dist/`, `.venv/`) — otherwise the git preflight stops after the first build.
8. **Extensions are excluded:** no task may implement anything listed in `spec/extensions.md`.

---

## 4. Status File (`spec/status/epic-NN-<slug>.md`)

```markdown
# Epic Status: epic-07 — HTML Simulation Report Generator

| Field         | Value |
|---------------|-------|
| Global Status | NOT_STARTED |
| Type          | evolution |
| Branch        | `epic/07-html-report` |
| Plan          | [epic-07-html-report.yaml](../plans/epic-07-html-report.yaml) |
| Depends on    | epic-06 |
| Started       | – |
| Completed     | – |

---

## phase-1: Report Data Model
**Phase Status:** NOT_STARTED
**Checkpoint CP-07-P1:** PENDING

| Task ID  | Name                         | Status      | Completed  | Notes |
|----------|------------------------------|-------------|------------|-------|
| task-1.1 | Create ReportModel records   | NOT_STARTED | –          |       |
| task-1.2 | Unit tests for ReportModel   | NOT_STARTED | –          |       |

---

## phase-2: ...

---

## Revision & Block Log

| Date | Ref (task / checkpoint) | Kind | Description | Resolution |
|------|-------------------------|------|-------------|------------|
```

- One task table per phase. No separate "completed tasks" table (avoids duplicated state).
- `Notes` holds short evidence, e.g. "./mvnw test → 104 tests, 0 failures".
- `Kind` in the log: `REVISE`, `BLOCKED`, `RETRY`, `RESUME`, `PLAN_CHANGE`, `USER_DECISION`, `APPROVED WITH NOTES`.
- Plans are fixed after planning. Changes to the **active** Epic's open tasks happen only by explicit user decision (`CLAUDE.md` § 2.3, `06-implement` § 1a), logged as `PLAN_CHANGE`; new tasks are appended at the end of their phase, execution order follows `depends_on`.
- The status file is updated on disk immediately at every transition (task `IN_PROGRESS` before touching code, `COMPLETE` right after validation) — it is the recovery point after an interrupted session (see `git-preflight.md` § Resume Mode).
- Checkpoint line after approval: `**Checkpoint CP-07-P1:** APPROVED (2026-06-08)` or `APPROVED WITH NOTES (2026-06-08): <notes>`.

---

## 5. Master Index (`spec/master_index.md`)

```markdown
# <Project Name> — Master Execution Index

| Epic ID | Type      | Title                          | Plan | Status file | Depends on |
|---------|-----------|--------------------------------|------|-------------|------------|
| epic-01 | initial   | Project Scaffold & Core        | [plan](plans/epic-01-scaffold.yaml) | [status](status/epic-01-scaffold.md) | – |
| epic-02 | initial   | Source Domains                 | [plan](plans/epic-02-source-domains.yaml) | [status](status/epic-02-source-domains.md) | epic-01 |
| epic-03 | bugfix    | Bugfix: Save Button Disabled   | [plan](plans/epic-03-bugfix-save-button.yaml) | [status](status/epic-03-bugfix-save-button.md) | epic-02 |

---

## Dependency Order

epic-01 ──► epic-02 ──► epic-03

---

## Spec Coverage

| Requirement | Epic(s) |
|-------------|---------|
| REQ-001     | epic-01 |
| REQ-002     | epic-01, epic-02 |
```

- Rows are append-only and never change after planning. The index has **no status value column** (the `Status file` column is only a link): an Epic's state lives only in its status file (`Global Status`), so implementation on an Epic branch never touches the index and planning on the default branch cannot conflict with it. `spec-tools status` shows the combined view.
- Links are relative to `spec/`.
- Spec Coverage lists every ACTIVE requirement; a requirement without an Epic is a planning gap.

### Active Epic selection (used by `06-implement`)
Status values are read from each Epic's status file (`Global Status`).
1. If an Epic is `IN_PROGRESS` → that Epic.
2. Otherwise the **lowest** Epic ID with `NOT_STARTED` whose `Depends on` Epics are all `COMPLETE`.
3. If none qualifies → report "no executable Epic" and stop.

---

## 6. Self-Check Before Finishing (planning skills)

- [ ] File names and `epic_id` share the same `epic-NN-<slug>`; branch is `epic/NN-<slug>`.
- [ ] All plan fields present with exact names; status values spelled exactly.
- [ ] ≤ 5 phases, ≤ 7 tasks per phase, one checkpoint per phase.
- [ ] Every AC in `spec_refs` is covered by a task; every task has validation tied to an ID or command.
- [ ] Unit tests in the same phase as their component; bugfix has a failing-first regression test.
- [ ] No new toolchain/dependency outside `spec/constraints.md` § Tech Stack.
- [ ] `initial` Epic: phase 1 puts the stack's build output and dependency folders into `.gitignore`.
- [ ] Status file lists every task as `NOT_STARTED`, every checkpoint as `PENDING`.
- [ ] Master index row, Dependency Order and Spec Coverage updated.
