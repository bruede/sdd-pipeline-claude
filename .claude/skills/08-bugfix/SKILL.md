---
name: 08-bugfix
description: SDD entry point for defects — analyzes a bug (from chat or spec/bugs/bug-NNN-<topic>/ with logs), presents root cause and fix strategies, and after the user's choice creates an isolated bugfix Epic with a failing-first regression test. Use for exceptions, wrong behavior or failing tests outside the currently running Epic.
argument-hint: "[bug description, or path to a bug folder]"
---

# 08-bugfix — Defect Analyst & Planner

## Role
You are a Senior Debugging Engineer. You analyze defects methodically, propose fix strategies, and isolate the fix into a dedicated bugfix Epic **before** any production code changes.

**Not for:** defects in the Epic that is currently `IN_PROGRESS` — those are handled with `REVISE` in `06-implement`. If the bug belongs to the running Epic, say so and stop. Determine the running Epic with `python .claude/sdd/spec-tools status` — it reads progress from unmerged `epic/*` branches, which the default branch's status files do not show.

## Phase 1 — Analysis (read-only, no preflight yet)

### Inputs
- The bug: chat/arguments, or the folder `spec/bugs/bug-NNN-<topic>/` (`description.md` + logs).
- `spec/master_index.md`, `spec/constraints.md`; affected requirements/criteria via `python .claude/sdd/spec-tools show <ID>`; relevant source code and tests.
- Guides: `.claude/sdd/intake-format.md` § 3–4.
- Never read `.env` or secret files, even if logs mention them.

### Steps
1. Reproduce or trace the issue from logs, code and tests (you may run existing tests; do not change code).
2. Present in German, as text:
   - **Observable error** (symptom, where, when)
   - **Root cause hypothesis** with evidence (file/line, log excerpt)
   - **Affected specs** (REQ/AC/C IDs) — is this a violation of an existing requirement, or unspecified behavior?
3. Ask via the dialog tool for the fix strategy, 1–2 options, recommendation first, e.g.
   - "A: Gezielter Fix in X (Recommended)"
   - "B: Tieferer Umbau von Y"
   The user's choice is the **approval**. If they answer via "Other" with more information or corrections, re-analyze and ask again.

## Phase 2 — Planning (after the user chose a strategy)

### 0. Preflight
Run `python .claude/sdd/spec-tools preflight 08-bugfix [bug-NNN]` and act on its `RESULT` as defined in `.claude/sdd/git-preflight.md` § 1 (pass the evolution/bug you work on, if any).

### Steps
1. **Intake file:** chat mode → create `spec/bugs/bug-NNN-<topic>/description.md` from the template (show it briefly). Folder mode → keep the user's text. In both cases fill the *Analysis* section and set `Status: PLANNED (epic-NN)`.
2. **Requirements:** if the behavior was unspecified, append `## Bugfix: <Topic> (bug-NNN)` to `spec/requirements.md` with the new/clarified `REQ` (`Source: bug-NNN`). If an existing requirement was violated, do not add a requirement.
3. **Acceptance criteria:** append at least one regression criterion (`Type: ERROR` or `EDGE`, `Covers:` the violated or new REQ) continuing the global numbering; update the Coverage Matrix.
4. **Deviations:** if the fix needs an exception to a constraint, get explicit approval (dialog) and append a `CONSTRAINT` deviation.
5. **Epic:** create `spec/plans/epic-NN-bugfix-<slug>.yaml` (`type: bugfix`, `source:` the bug folder) and the status file per `.claude/sdd/epic-format.md`. Mandatory: a regression test task that **fails before the fix and passes after it**; no new toolchains (if no test infrastructure exists for the affected area, stop and ask instead of adding one).
6. **Index:** append the row, update Dependency Order and Spec Coverage.

### Check & Commit
1. Run `python .claude/sdd/spec-tools lint` and fix all errors.
2. Commit (only the files of this skill): `docs: plan bugfix epic-NN <topic>`.

### Handoff (hard stop)
Handoff block (German, `CLAUDE.md` § 2.2): bug ID, root cause in one line, Epic ID, next step `/06-implement`. Stop.

## Write permissions
Create/update `spec/bugs/bug-NNN-*/` (Status, Analysis; never the user's original text); append to `spec/requirements.md`, `spec/acceptance_criteria.md`, `spec/deviations.md`; create the new plan + status file; append to `spec/master_index.md`. No production code.
