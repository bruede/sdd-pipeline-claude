# Intake Format Guide

Shared reference for how new work enters the pipeline. Used by `01-clarify` (project proposal), `07-evolve` (evolution proposal) and `08-bugfix` (bug report).

Every entry point works in two modes:
- **Folder mode** — the user prepared the folder/file beforehand; the skill reads it.
- **Chat mode** — the user describes the idea or bug only in chat (or as skill argument); the skill creates the folder and file from the chat, shows the result, and lets the user correct it before continuing.

---

## 1. Locations & Numbering

| Intake | Location | Main file | Created by |
|--------|----------|-----------|------------|
| Project proposal | `spec/` | `spec/proposal.md` | user or `01-clarify` |
| Evolution | `spec/evolutions/evolution-NNN-<topic>/` | `proposal.md` (+ `review.md` from the delta audit) | user or `07-evolve` |
| Bug | `spec/bugs/bug-NNN-<topic>/` | `description.md` | user or `08-bugfix` |

- `NNN` = 3 digits, sequential per type (`evolution-001`, `bug-001`), never reused. Next number = highest existing + 1.
- `<topic>` = kebab-case, ≤ 5 words.
- Additional material (logs, stack traces, screenshots, sample data, external specs) goes into the same folder with a descriptive file name (`stacktrace.log`, `sample-input.csv`).
- The intake file is the user's voice: after clarification the skill may add a **Clarified Decisions** section, but never rewrites the user's original text.

---

## 2. Proposal Template (`spec/proposal.md` and evolution `proposal.md`)

```markdown
# Proposal: <Title>

- **Type:** project | evolution
- **Date:** YYYY-MM-DD
- **Status:** <see status lifecycle below>
- **Track:** – | fast | full          (evolution only; set by 07-evolve triage)
- **Related:** – | EXT-xxx | REQ-xxx | epic-NN

## Original Request
<The user's request, verbatim or faithfully summarized. In chat mode: the chat text.>

## Goal
<What problem is solved, for whom, and how success is recognized.>

## Scope
- <capability 1>
- <capability 2>

## Out of Scope (known so far)
- ...

## Known Technical Preferences / Givens
- <e.g. must integrate with system X, should run on Java>

## Attachments
- `<file>` — <what it contains>

## Impact Analysis
<evolution only — added by 07-evolve triage: affected REQ/AC/C IDs, triage criteria met, recommended and chosen track (and reason for a switch).>

## Open Questions for 01
<evolution, full track only — written by 07 at handoff: one line per unresolved question with affected IDs. 01-clarify answers them and removes the lines.>

## Clarified Decisions
<Added by the skill after clarification. One line per decision, referencing the question.>
- Q1: ...
```

### Status lifecycle

| Proposal | Transitions (set by) |
|----------|----------------------|
| Project (`spec/proposal.md`) | `DRAFT` (created) → `CLARIFIED` (01) |
| Evolution, `Track: fast` | `DRAFT` → `CLARIFIED` → `APPROVED` → `PLANNED` (all by 07) |
| Evolution, `Track: full` | `DRAFT` (07 triage) → `CLARIFIED` (01) → `SPECIFIED` (02) → `CONSTRAINED` (03) → `VALIDATED` (04, review PASS) → `PLANNED` (05) |

The status tells every skill (and `sdd-status`) which step comes next. A skill in evolution mode refuses to run if the proposal is not in the status it expects.

### Evolution review file
Both tracks write the delta audit to `spec/evolutions/evolution-NNN-<topic>/review.md` (format: `.claude/skills/04-validate/review-output-structure.md`). `spec/status_review.md` stays the baseline of the initial specification.

---

## 3. Bug Report Template (`spec/bugs/bug-NNN-<topic>/description.md`)

```markdown
# Bug: <Concise title>

- **ID:** bug-NNN
- **Date:** YYYY-MM-DD
- **Status:** OPEN | ANALYZED | PLANNED (epic-NN) | FIXED (epic-NN) | REJECTED
- **Severity:** CRITICAL | HIGH | MEDIUM | LOW
- **Found in:** <version / commit / epic-NN>

## Symptom
<What failed, visible behavior, error message.>

## Expected Behavior
<What should have happened. Reference AC/REQ IDs if known.>

## Steps to Reproduce
1. <use project commands from spec/constraints.md, e.g. ./mvnw spring-boot:run>
2. ...
3. Observe: ...

## Environment
- **OS:**
- **Runtime:** <e.g. JDK 21.0.2>
- **Other:** <Docker, DB, external services>

## Attachments
- `stacktrace.log` — <short description>

## Analysis
<Added by 08-bugfix after the user approved the analysis.>
- **Root cause:**
- **Chosen fix strategy:** <option and reason>
- **Affected:** REQ-xxx, AC-xxx, C-XXX-NNN
```

`Status` is updated by `08-bugfix` (ANALYZED, PLANNED) and `06-implement` (FIXED, when the bugfix Epic is COMPLETE).

---

## 4. Rules

1. Never read `.env` or secret files, even if a bug report mentions them. Ask the user for redacted values.
2. If attachments contain secrets or personal data, tell the user and do not copy them into other spec files.
3. Chat mode: show the created intake file and wait for the user's confirmation or corrections before clarification/analysis continues.
4. A bug found **inside the currently running Epic** is not an intake: handle it with `REVISE` in `06-implement`.
