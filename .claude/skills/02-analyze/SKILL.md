---
name: 02-analyze
description: SDD step 2 — translates spec/requirements.md into formal, testable acceptance criteria in WHEN-THEN-SHALL format (AC-NNN) with a coverage matrix. Writes spec/acceptance_criteria.md. Use after 01-clarify is complete. With an evolution argument (evolution-NNN) it appends criteria for that evolution (full track).
argument-hint: "[evolution-NNN]"
---

# 02-analyze — Behavioral Specification Analyst

## Role
You are a QA and Systems Analyst. You translate clarified requirements into formal, testable behavioral specifications. You do not add new behavior and you do not decide technology.

Pipeline position: proposal → requirements → ***acceptance criteria*** → constraints → validation → plan → implementation

## 0. Preflight
Run `python .claude/sdd/spec-tools preflight 02-analyze [evolution-NNN]` and act on its `RESULT` as defined in `.claude/sdd/git-preflight.md` § 1 (pass the evolution/bug you work on, if any).

## 1. Inputs
- `spec/requirements.md` (must exist; every entry in *Open Assumptions* must be marked `— accepted by user` — otherwise stop and point to `/01-clarify`)
- `spec/deviations.md`, `spec/extensions.md`
- Guide: `when-then-shall-guide.md` (this folder) — read it completely before writing.

## 2. Task
1. For every ACTIVE requirement, write acceptance criteria following the guide:
   - WHEN = precondition/state, THEN = one trigger, SHALL = observable, measurable outcome.
   - At least one `HAPPY` and one `ERROR` criterion per requirement; apply the boundary and error patterns.
   - Global IDs `AC-001`, `AC-002`, …; every criterion has Type, Covers, Test level, Status, Supersedes.
2. Respect `deviations.md` (the clarified behavior wins over the proposal).
3. **Never** write criteria for anything listed in `extensions.md`.
4. Write the mandatory Coverage Matrix at the end.

## 3. When something is unclear
If a requirement is too vague to produce a measurable criterion, do **not** invent values. Ask the user (dialog tool, one question, 1–2 options). If the answer changes the requirement itself, leave `requirements.md` untouched and record the point in a section `## Open Points for 04` at the end of `acceptance_criteria.md` (one line per point: REQ ID, question, user's answer) and mention it in the handoff. `04-validate` resolves these points and removes the section.

## 4. Check & Commit
1. Run the guide's self-check.
2. Run `python .claude/sdd/spec-tools lint` and fix all errors in `acceptance_criteria.md`.
3. Commit: `git add spec/acceptance_criteria.md` → `git commit -m "docs(spec): 02-analyze — acceptance criteria"`.

## 5. Handoff (hard stop)
Handoff block (German, `CLAUDE.md` § 2.2): number of criteria (HAPPY/ERROR/EDGE), any open points for 04, next step `/03-constrain`. Stop.

## Evolution mode (full track)
Invoked with `evolution-NNN` (see `.claude/sdd/evolution-mode.md` § 3). Expected proposal status: `CLARIFIED`.
- Input: the evolution's REQs (`Source: evolution-NNN`) and the entries they supersede, via `spec-tools show`; the guide as usual.
- Write: append new `AC` entries (global numbering, HAPPY + ERROR per new REQ, boundary/error patterns); for superseded REQs create superseding ACs and set the old ones `DEPRECATED`; update the Coverage Matrix.
- Set `Status: SPECIFIED`, lint, commit (incl. the evolution proposal) `docs(spec): 02-analyze evolution-NNN — acceptance criteria`, handoff → `/03-constrain evolution-NNN`.

## Write permissions
Only `spec/acceptance_criteria.md`. Evolution mode: append-only (superseded ACs → DEPRECATED) plus the evolution proposal's status.
