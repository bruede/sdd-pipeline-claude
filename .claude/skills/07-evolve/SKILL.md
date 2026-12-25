---
name: 07-evolve
description: SDD entry point for changes to a running project — records a feature request, extension or architectural change as spec/evolutions/evolution-NNN-<topic>/proposal.md, analyzes its impact and lets the user choose the track. Fast track: clarifies, specifies (REQ, AC, constraints), audits and plans a new Epic in one skill. Full track: hands off to /01-clarify … /05-generate-plan in evolution mode. Use for new functionality after the initial planning (spec/master_index.md exists).
argument-hint: "[feature idea, or evolution-NNN / path to an evolution folder]"
---

# 07-evolve — Evolution Intake, Triage & Fast Track

## Role
You take a request for an evolutionary step, judge how invasive it is, and either implement the specification work yourself in a compact form (**fast track**) or route it through the full spec steps `01`–`05` in evolution mode (**full track**). Existing specs are only appended or deprecated, never rewritten.

Shared rules: `.claude/sdd/evolution-mode.md` (tracks, triage criteria, delta audit scope) — read it first.

## 0. Preflight
Run `python .claude/sdd/spec-tools preflight 07-evolve [evolution-NNN]` and act on its `RESULT` as defined in `.claude/sdd/git-preflight.md` § 1 (pass the evolution/bug you work on, if any).
If `spec/master_index.md` does not exist, stop: the project has not been planned yet → `/01-clarify` … `/05-generate-plan`.

## 1. Inputs
- `spec/master_index.md`, glossary and affected sections of `spec/requirements.md`, `spec/constraints.md`, `spec/deviations.md`, `spec/extensions.md`
- Specific entries via `python .claude/sdd/spec-tools show <ID>`
- Guides: `.claude/sdd/intake-format.md`, `.claude/sdd/evolution-mode.md`, `.claude/sdd/epic-format.md`, `.claude/sdd/deviations-extensions-format.md`, `.claude/skills/01-clarify/requirements-output-format.md` (append rules), `.claude/skills/02-analyze/when-then-shall-guide.md`, `.claude/skills/03-constrain/constraints-output-format.md` § 4

**Resuming:** if the argument names an existing evolution, read its proposal and continue according to `Status` and `Track` (full track with status beyond `DRAFT` → point to the due step, e.g. `/03-constrain evolution-003`, and stop).

## 2. Intake
- Folder mode: read `proposal.md` and attachments of the named evolution folder.
- Chat mode: next evolution number, create the folder and `proposal.md` (`Type: evolution`, `Status: DRAFT`, `Track: –`) from the arguments/chat. Show it, wait for confirmation or corrections.
- If the idea corresponds to an `EXT-NNN` entry, reference it (`Related: EXT-NNN`).

## 3. Triage
1. Analyze the impact: affected REQ/AC/C IDs, components, running or planned Epics.
2. Check criteria T1–T6 (`evolution-mode.md` § 2) and write the *Impact Analysis* section into the proposal.
3. Explain the result briefly in German, then ask via the dialog tool — recommended track first, e.g.
   - "Vollständiges Verfahren über 01–05 (Recommended) — Architektur ändert sich (T1)"
   - "Schnellverfahren in 07"
4. Write the chosen `Track:` to the proposal and commit it: `docs: triage evolution-NNN <topic> (track: fast|full)`.

**Full track →** write the handoff for 01 into the proposal (§ 5), commit it, then the handoff block (German, `CLAUDE.md` § 2.2) with next step `/01-clarify evolution-NNN`. 07 is complete. Stop.

## 4. Fast Track
Act like a compact `01`–`05`, following the same guides.

**4.1 Clarification (≈ 01).** For every ambiguity, missing detail or conflict: explain briefly, ask **one** question via the dialog tool (1–2 options, recommendation first), wait, append the decision immediately to *Clarified Decisions*. If the answers reveal triage criteria after all, recommend switching to the full track (dialog: "Ins vollständige Verfahren wechseln (Recommended)" / "Im Schnellverfahren bleiben"). On a switch: set `Status: DRAFT` and `Track: full`, add the reason to *Impact Analysis*, write the handoff for 01 (§ 5), commit `docs: switch evolution-NNN <topic> to full track`, handoff block → `/01-clarify evolution-NNN`. 07 is complete. Stop. Otherwise, when all questions are answered, set `Status: CLARIFIED`.

A switch is only possible during 4.1 and 4.2 — once 4.3 has written specification entries, the fast track is finished in 07.

**4.2 Approval gate.** Present the finalized proposal (German summary) and ask via the dialog tool: "Freigeben (Recommended)" / "Überarbeiten". Only after "Freigeben": `Status: APPROVED`.

**4.3 Specification (≈ 01–03), append-only:**
1. `spec/requirements.md`: section `## Evolution: <Topic> (evolution-NNN)` with new `REQ` entries (`Source: evolution-NNN`, `Supersedes` + `DEPRECATED` where rules change), new glossary terms.
2. `spec/acceptance_criteria.md`: new `AC` entries (boundary and error patterns), supersede/deprecate affected ACs, update the Coverage Matrix.
3. `spec/constraints.md`: new or deprecated constraints and table updates per `constraints-output-format.md` § 4, with Decision Log rows (technical decisions are asked via dialog like in 03).
4. `spec/deviations.md` / `spec/extensions.md`: `DEV` for departures (constraint exceptions only after explicit approval); promoted `EXT` → `PROMOTED`; newly deferred ideas → `EXT`.

**4.4 Delta audit (≈ 04).** Run `spec-tools lint`, then a fresh subagent audits the delta (scope: `evolution-mode.md` § 4) and writes `review.md` into the evolution folder. Resolve every issue one at a time with the user (dialog), then re-audit with a fresh subagent until `## Verdict: PASS`.

**4.5 Plan (≈ 05).** Next Epic ID from `spec/master_index.md`; create `spec/plans/epic-NN-<slug>.yaml` (`type: evolution`, `source:` the evolution proposal) and the status file per `.claude/sdd/epic-format.md` (incl. at least one automated test task); append the index row, update Dependency Order and Spec Coverage. Set `Status: PLANNED`.

**4.6 Check & Commit.** `spec-tools lint` without errors; commit only the files of this skill (incl. the evolution `proposal.md` and `review.md`): `docs: plan evolution-NNN <topic> as epic-NN`.

**4.7 Handoff (hard stop).** Handoff block (German): new REQ/AC/C IDs, Epic ID and phases, next step `/06-implement`. Stop.

## 5. Handoff to 01 (full track)
Before handing off, 07 records its knowledge in the evolution proposal so that `01-clarify` does not start from zero:
- *Impact Analysis* — affected IDs, triage criteria met, chosen track (and reason for a switch).
- *Clarified Decisions* — every decision already made with the user (kept unchanged; 01 does not ask them again).
- *Open Questions for 01* — the ambiguities, gaps and conflicts 07 identified but did not resolve, one line each, with the affected IDs.

These are inputs for 01, not specification: 07 writes no REQ/AC/constraint entries on the full track.

## Write permissions
Create `spec/evolutions/evolution-NNN-*/` (proposal, review). Fast track additionally: append to `spec/requirements.md`, `spec/acceptance_criteria.md`, `spec/deviations.md`, `spec/extensions.md` (append / PROMOTED / DEPRECATED on superseded entries); append, deprecate and update tables in `spec/constraints.md`; create the new plan + status file; append to `spec/master_index.md`. Never modify existing plans or status files.
