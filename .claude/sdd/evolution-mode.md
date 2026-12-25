# Evolution Mode Guide

Shared reference for how a change to a **running project** (after initial planning) moves through the pipeline. Used by `07-evolve` (intake, triage, fast track) and by `01`–`05` in evolution mode (full track).

---

## 1. Two Tracks

| Track | When | Who does the work |
|-------|------|-------------------|
| **fast** | Contained change: no architectural shift, few affected entries, one Epic | `07-evolve` alone — compact clarification, specs, constraints, delta audit and plan in one skill |
| **full** | Invasive change (see triage criteria) | `07-evolve` does intake + triage, then the user runs `/01-clarify evolution-NNN` … `/05-generate-plan evolution-NNN` — the same steps as a project start, with the same dialogs, guides, hard stops and handoffs |

Both tracks produce the same artifacts: appended `REQ`/`AC`, appended or deprecated constraints, `DEV`/`EXT` entries, a delta review (`review.md` in the evolution folder), one or more Epics of type `evolution`.

---

## 2. Triage (07-evolve)

After intake, `07-evolve` analyzes the impact (affected `REQ`, `AC`, `C-*`, components, Epics) and checks these criteria:

| # | Criterion | Typical signal |
|---|-----------|----------------|
| T1 | Architecture or tech stack changes | new/changed `MUST` constraint in ARCH/STACK, new framework, new persistence, new integration style |
| T2 | Existing behavior is replaced | existing `REQ`/`AC` would be superseded, not only extended |
| T3 | Breaking data or API change | migration, incompatible payload, removed endpoint/field |
| T4 | Security-relevant | authentication, authorization, secrets, personal data |
| T5 | Large scope | likely more than one Epic, or more than ~5 new requirements |
| T6 | High uncertainty | more than ~5 open questions after reading the proposal |

**Recommendation:** any of T1–T4, or two or more of T5–T6 → recommend **full**; otherwise **fast**.
Record the analysis in the proposal's *Impact Analysis* section (criteria met, affected IDs, recommendation), then ask the user via the dialog tool — recommended track first. The user's choice is final and is written to `Track:`.

07 recommends a switch from fast to full when clarification reveals triage criteria; the switch is only possible before 07 writes specification entries (fast-track steps 4.1–4.2). On a switch 07 resets `Status: DRAFT`, sets `Track: full`, records its handoff for 01 in the proposal (*Impact Analysis*, *Clarified Decisions*, *Open Questions for 01*) and is complete. Switching from full to fast is not possible.

---

## 3. Invocation in Evolution Mode

A spec skill runs in evolution mode when its argument names an evolution: `evolution-NNN`, `evolution-NNN-<topic>` or the folder path `spec/evolutions/evolution-NNN-<topic>/`.

Every skill in evolution mode:
1. Runs `spec-tools preflight <skill> evolution-NNN` (`.claude/sdd/git-preflight.md` § 1).
2. Reads the proposal and checks `Track: full` and the **expected status** (table below). Wrong status → stop and name the step that is due. **Exception (interrupted run):** if the status already equals this skill's *target* status and the preflight returned `RESUME` listing this skill's files as `own:`, the previous run was interrupted before its commit — review the files, run lint and commit, then hand off.
3. Reads existing specs **selectively**: glossary, the entries listed in *Impact Analysis*, and everything else via `spec-tools show`. Reads a whole spec file only where the skill's own section says so.
4. **Appends — never rewrites.** New entries continue the global numbering. Changed behavior → new entry with `Supersedes`, old entry set to `DEPRECATED`. Every new entry carries `Source: evolution-NNN`.
5. Persists dialog decisions immediately (*Clarified Decisions* in the proposal; Decision Log in constraints).
6. Sets the next proposal status **first**, then runs `spec-tools lint`, then commits its files **including the evolution `proposal.md`**, and ends with a handoff naming the next step with the evolution argument (e.g. `/02-analyze evolution-003`).

| Skill | Expected status | Writes | Sets status |
|-------|-----------------|--------|-------------|
| `01-clarify` | `DRAFT` | proposal (*Clarified Decisions*), `requirements.md` section `## Evolution: <Topic> (evolution-NNN)`, `deviations.md`, `extensions.md` | `CLARIFIED` |
| `02-analyze` | `CLARIFIED` | `acceptance_criteria.md` (new ACs for the evolution's REQs, supersede/deprecate affected ACs, Coverage Matrix) | `SPECIFIED` |
| `03-constrain` | `SPECIFIED` | `constraints.md` (new constraints, deprecations, Tech Stack/Commands/Structure updates, Decision Log rows referencing evolution-NNN), `deviations.md` | `CONSTRAINED` |
| `04-validate` | `CONSTRAINED` | `evolutions/evolution-NNN-*/review.md`; fixes in the delta entries | `VALIDATED` (on PASS) |
| `05-generate-plan` | `VALIDATED` | new Epic(s) `type: evolution`, appended `master_index.md` rows | `PLANNED` |

---

## 4. Delta Audit Scope (04 in evolution mode and 07 fast track)

The independent subagent audits:
- every entry with `Source: evolution-NNN` (REQ, AC, C-*, DEV, EXT),
- every entry those reference or supersede, and every entry listed in *Impact Analysis*,
- the glossary and § 3 Build & Test Commands / § 4 Project Structure of `constraints.md`,
- contradictions between the new entries and any **ACTIVE** entry of the whole spec (the subagent may search with `spec-tools show` and grep).

Report format and verdict rules: `.claude/skills/04-validate/review-output-structure.md` (strict PASS/FAIL), written to the evolution folder's `review.md`.
