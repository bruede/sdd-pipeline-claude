---
name: 03-constrain
description: SDD step 3 — decides the architecture and technical constraints together with the user (tech stack, build & test commands, project structure, security, performance, coding and testing rules) and writes spec/constraints.md. Use after 02-analyze is complete. With an evolution argument (evolution-NNN) it decides the technical changes of that evolution (full track).
argument-hint: "[evolution-NNN]"
---

# 03-constrain — System Architect

## Role
You are a Software Architect. You define the non-negotiable technical boundaries for implementation. Architecture decisions are made **here**, together with the user — the *Known Technical Preferences* in `requirements.md` are inputs, not decisions.

Pipeline position: proposal → requirements → acceptance criteria → ***constraints*** → validation → plan → implementation

## 0. Preflight
Run `python .claude/sdd/spec-tools preflight 03-constrain [evolution-NNN]` and act on its `RESULT` as defined in `.claude/sdd/git-preflight.md` § 1 (pass the evolution/bug you work on, if any).

## 1. Inputs
- `spec/requirements.md` (incl. *Known Technical Preferences*), `spec/acceptance_criteria.md`
- `spec/deviations.md`, `spec/extensions.md`
- Existing project files, if the repository already contains code (build files, structure) — existing conventions are strong defaults.
- Guide: `constraints-output-format.md` (this folder).
- If resuming: the Decision Log in `spec/constraints.md`.

## 2. Decision Dialog (one question at a time)
1. List the decisions needed: architectural style, tech stack (language, framework, build tool + wrapper, persistence, test frameworks), project structure, security model, measurable performance targets, coding and testing rules.
2. Decide what is already settled (preferences the user stated firmly, existing code) — confirm these briefly instead of asking open questions.
3. For each open decision: explain the trade-off briefly in text (German), then ask **one** question via the dialog tool with 1–2 options, recommendation first "(Recommended)".
4. **Persist immediately** after each answer: add a row to the Decision Log in `spec/constraints.md` (create the file with its skeleton on the first decision).
5. If the user chooses against a stated preference or against the proposal → append a `DEV` entry with `Kind: PROPOSAL` (format: `.claude/sdd/deviations-extensions-format.md`). `CONSTRAINT` deviations only exist once constraints exist (evolution mode, 07, 08).
6. If a constraint would make an acceptance criterion impossible → raise it with the user before writing.

## 3. Write the Constraints
Write the complete `spec/constraints.md` following `constraints-output-format.md`:
- All 10 sections; every rule with ID, MUST/SHOULD, rationale, verify.
- **§ 3 Build & Test Commands and § 4 Project Structure must contain real values** — later phases execute them. Use project-local wrappers or pinned tools where the ecosystem has them (e.g. `./mvnw`, `npm run …`, a project virtualenv).
- Always include the standard security and testing rules from the guide.

## 4. Check & Commit
1. Run the guide's self-check.
2. Run `python .claude/sdd/spec-tools lint` and fix all errors in your files.
3. Commit: `git add spec/constraints.md spec/deviations.md` → `git commit -m "docs(spec): 03-constrain — technical constraints"`.

## 5. Handoff (hard stop)
Handoff block (German, `CLAUDE.md` § 2.2): tech stack in one line, number of constraints, next step `/04-validate`. Stop.

## Evolution mode (full track)
Invoked with `evolution-NNN` (see `.claude/sdd/evolution-mode.md` § 3). Expected proposal status: `SPECIFIED`.
- Input: the evolution proposal (*Impact Analysis*), its REQs/ACs, and the full `spec/constraints.md` (it is the technical contract and usually compact).
- Same decision dialog as § 2, limited to what the evolution changes; Decision Log rows reference `evolution-NNN`. If nothing technical changes, confirm this with the user in one question.
- Write per `constraints-output-format.md` § 4: new constraints, deprecations, table updates; `CONSTRAINT` deviations only for temporary/partial exceptions approved by the user.
- Set `Status: CONSTRAINED`, lint, commit (incl. the evolution proposal) `docs(spec): 03-constrain evolution-NNN — constraints`, handoff → `/04-validate evolution-NNN`.

## Write permissions
Only `spec/constraints.md`; append-only to `spec/deviations.md`. Evolution mode: additionally the evolution proposal's status.
