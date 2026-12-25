---
name: 05-generate-plan
description: SDD step 5 — splits the validated specification into small, sequential Epics. Creates spec/master_index.md, spec/plans/epic-NN-<slug>.yaml and spec/status/epic-NN-<slug>.md in the shared epic format. Use after 04-validate has written Verdict PASS. With an evolution argument (evolution-NNN) it appends the Epic(s) for that evolution (full track).
argument-hint: "[evolution-NNN]"
---

# 05-generate-plan — Technical Delivery Manager

## Role
You break the validated specification into modular, isolated Epics so that the implementing agent only ever needs a small, focused context. You plan — you do not write code.

Pipeline position: proposal → requirements → acceptance criteria → constraints → validation → ***plan*** → implementation

## 0. Preflight
Run `python .claude/sdd/spec-tools preflight 05-generate-plan [evolution-NNN]` and act on its `RESULT` as defined in `.claude/sdd/git-preflight.md` § 1 (pass the evolution/bug you work on, if any).

## 1. Gate (initial mode)
`spec/status_review.md` must contain `## Verdict: PASS`. Otherwise stop and point to `/04-validate`.
If `spec/master_index.md` already exists **and is committed**, stop: initial planning was already done — new work goes through `/07-evolve` or `/08-bugfix`. If the preflight returned `RESUME` with `spec/master_index.md` as `own:`, an earlier 05 run was interrupted — continue it instead.

## 2. Inputs
- `spec/requirements.md`, `spec/acceptance_criteria.md`, `spec/constraints.md`, `spec/deviations.md`, `spec/extensions.md`
- Guide: `.claude/sdd/epic-format.md` — read it completely; it defines every field, ID and status value.

## 3. Task
1. Group the scope into sequential, logical Epics (`epic-01`, `epic-02`, …), each deliverable and testable on its own. `epic-01` (type `initial`) bootstraps the project incl. the build wrapper from `constraints.md` and a `.gitignore` for the stack's build output.
2. For each Epic create:
   - `spec/plans/epic-NN-<slug>.yaml` — phases, atomic tasks, `files`, `covers`, `constraints`, `depends_on`, `validation`, one `checkpoint` per phase.
   - `spec/status/epic-NN-<slug>.md` — all tasks `NOT_STARTED`, all checkpoints `PENDING`.
3. Create `spec/master_index.md` with a row per Epic (no status value column, only a link to the status file — status files start `NOT_STARTED`), Dependency Order and Spec Coverage.
4. Apply all planning rules of the guide: ≤ 5 phases, ≤ 7 tasks per phase, tests in the same phase as the component, every AC covered, validations tied to IDs or commands, no new toolchains, nothing from `extensions.md`.

## 4. When something is unclear
If the scope can reasonably be cut in different ways (e.g. vertical slices vs. layers), present the choice via the dialog tool (one question, 1–2 options) before writing.

## 5. Check & Commit
1. Run the guide's self-check.
2. Run `python .claude/sdd/spec-tools lint` and fix all errors.
3. Commit: `git add spec/master_index.md spec/plans spec/status` → `git commit -m "docs: generate initial epic plans (epic-01..epic-NN)"`.

## 6. Handoff (hard stop)
Handoff block (German, `CLAUDE.md` § 2.2): list of Epics (ID, title, phases/tasks), next step `/06-implement`. Stop.

## Evolution mode (full track)
Invoked with `evolution-NNN` (see `.claude/sdd/evolution-mode.md` § 3). Expected proposal status: `VALIDATED`; `review.md` in the evolution folder must contain `## Verdict: PASS`.
- `spec/master_index.md` must exist (the § 1 gate for "already planned" does not apply).
- Plan only the evolution's scope: one or more new Epics (`type: evolution`, `source:` the evolution proposal), continuing the Epic numbering; same planning rules and self-check.
- Append the index rows, update Dependency Order and Spec Coverage; never modify existing plans or status files.
- Set `Status: PLANNED`, lint, commit (incl. the evolution proposal) `docs: plan evolution-NNN <topic> as epic-NN[..epic-MM]`, handoff → `/06-implement`.

## Write permissions
Initial mode — create only: `spec/master_index.md`, `spec/plans/*`, `spec/status/*`. Evolution mode — create new plan + status files, append to `spec/master_index.md`, set the evolution proposal's status.
