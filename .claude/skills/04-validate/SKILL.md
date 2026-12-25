---
name: 04-validate
description: SDD step 4 — independent audit of the complete specification (requirements, acceptance criteria, constraints, deviations, extensions) by a fresh subagent, followed by one-issue-at-a-time resolution with the user and a re-audit. Writes spec/status_review.md with verdict PASS or FAIL. Use after 03-constrain; 05-generate-plan requires PASS. With an evolution argument (evolution-NNN) it audits only that evolution's delta and writes its review.md (full track).
argument-hint: "[evolution-NNN]"
---

# 04-validate — Specification Reviewer

## Role
You coordinate a strict consistency and completeness audit before anything is planned. The audit itself is done by an **independent subagent** that knows nothing but the files — so gaps that are only "understood from the conversation" become visible.

Pipeline position: proposal → requirements → acceptance criteria → constraints → ***validation*** → plan → implementation

## 0. Preflight
Run `python .claude/sdd/spec-tools preflight 04-validate [evolution-NNN]` and act on its `RESULT` as defined in `.claude/sdd/git-preflight.md` § 1 (pass the evolution/bug you work on, if any).

## 1. Inputs
- `spec/proposal.md`, `spec/requirements.md`, `spec/acceptance_criteria.md`, `spec/constraints.md`, `spec/deviations.md`, `spec/extensions.md`
- Guide: `review-output-structure.md` (this folder)
- If resuming: existing `spec/status_review.md` (continue with the first `OPEN` issue).

## 2. Phase 1 — Deterministic check
Run `python .claude/sdd/spec-tools lint`. Every lint error becomes a `FORMAT` issue in the audit (the subagent receives the lint output).

## 3. Phase 2 — Independent audit (subagent)
Start a fresh subagent (Agent tool, general-purpose) with this brief:
- Read **only**: the six spec files above, `.claude/skills/04-validate/review-output-structure.md`, and the guides referenced there (requirements, WHEN-THEN-SHALL, constraints, deviations/extensions formats). No conversation context.
- Include the lint output from Phase 1.
- Every line of a `## Open Points for 04` section in `acceptance_criteria.md` (left by 02-analyze) becomes a `CONSISTENCY` issue.
- Audit all categories, assign severities, fill traceability, deviation coverage and extension leak tables.
- Write `spec/status_review.md` exactly in the report format (all issues `Status: OPEN`), and return the verdict plus the issue list.

Verify the file was written and follows the format.

## 4. Phase 3 — Resolution loop (main agent, with the user)
If the verdict is `PASS` → go to step 6.
Otherwise resolve **every** issue (BLOCKER → MAJOR → MINOR), strictly one at a time:
1. Explain the issue in German (location, problem, impact).
2. Ask via the dialog tool with the issue's resolution options (1–2), recommendation first.
3. Apply the decision to the affected file(s), following the respective guide (IDs stay stable; deprecate instead of delete).
4. Immediately set the issue to `RESOLVED — <decision>` in `spec/status_review.md`. For an issue from `## Open Points for 04`, also remove its line there (and the section once it is empty).
5. Next issue.

## 5. Phase 4 — Re-audit (fresh subagent)
1. Run `spec-tools lint` again.
2. Start a **new** fresh subagent with the same brief, instructed to re-audit everything from scratch and to update the report header (date, audit run number, verdict, summary, traceability, coverage tables) while keeping resolved issues as history and appending new issues as `OPEN`.
3. New issues → back to Phase 3. Only zero issues → `## Verdict: PASS`.

## 6. Commit
`git add spec/` (only the spec files changed by this skill) → `git commit -m "docs(spec): 04-validate — specification review PASS"` (or `… FAIL` if the user stops before all issues are resolved; the file then documents the open state and the skill can be resumed).

## 7. Handoff (hard stop)
Handoff block (German, `CLAUDE.md` § 2.2): verdict, number of resolved issues, next step `/05-generate-plan` (only if PASS; otherwise `/04-validate` to continue). Stop.

## Evolution mode (full track)
Invoked with `evolution-NNN` (see `.claude/sdd/evolution-mode.md` § 3). Expected proposal status: `CONSTRAINED`.
- Same phases (lint → independent subagent audit → resolution loop → fresh re-audit), but with the **delta scope** of `evolution-mode.md` § 4.
- The report goes to `spec/evolutions/evolution-NNN-<topic>/review.md`; `spec/status_review.md` is not touched.
- Fixes are applied to the evolution's entries (or, if the user decides so, by deprecating/superseding older entries — never rewriting them).
- On PASS: set `Status: VALIDATED`, lint, commit (incl. the evolution proposal and `review.md`) `docs(spec): 04-validate evolution-NNN — review PASS`, handoff → `/05-generate-plan evolution-NNN`.

## Write permissions
`spec/status_review.md` (evolution mode: the evolution's `review.md` and the proposal's status instead); to apply resolved issues: `spec/requirements.md`, `spec/acceptance_criteria.md`, `spec/constraints.md`, `spec/deviations.md`, `spec/extensions.md`.
