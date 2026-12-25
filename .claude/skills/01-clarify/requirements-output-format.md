# Requirements Output Format

Reference for `01-clarify` (initial creation) and `07-evolve` (append-only extensions). Defines the structure of `spec/requirements.md`.

`spec/requirements.md` is the **single source of truth for WHAT the system must do**:
- `02-analyze` derives acceptance criteria from it and references requirement IDs (`Covers: REQ-xxx`).
- `03-constrain` reads the *Known Technical Preferences* as input for architecture decisions.
- `04-validate` checks that every requirement is unambiguous and covered by acceptance criteria.

---

## 1. Requirement Entry Format

```markdown
#### REQ-<NNN> — <Short title>
- **Priority:** MUST | SHOULD | COULD
- **Source:** proposal | clarification Q<n> | evolution-<XXX> | bug-<NNN>
- **Status:** ACTIVE | DEPRECATED
- **Supersedes:** – | REQ-xxx

<Description: 1–4 sentences, describing observable system behavior from the
perspective of a user or calling system. Use glossary terms only.>

**Rules / Details:**
- <business rule, value range, format, limit>

**Error cases:**
- <what happens on invalid input, missing permission, unavailable dependency>

**Edge cases (clarified):**
- <boundary condition and the agreed behavior>
```

- IDs are global (`REQ-001`, `REQ-002`, ...), never renumbered and never reused.
- `Source: clarification Q<n>` refers to the numbered entry in the *Clarification Log* (section 7), so every decision stays traceable.
- Obsolete requirement: keep it, set `Status: DEPRECATED`.
- Changed requirement (via `07-evolve`): new requirement with `Supersedes: REQ-xxx`; set the old one to `DEPRECATED`.

---

## 2. Mandatory Sections of `spec/requirements.md`

```markdown
# Requirements

## 1. Context & Goal
Problem statement, business goal, and success criteria (measurable where possible).
Link: [proposal](proposal.md)

## 2. Users & Actors
| Actor | Description | Main goals |
|-------|-------------|------------|

## 3. Glossary
| Term | Definition |
|------|------------|
All later documents (acceptance criteria, constraints, code) use exactly these terms.

## 4. Functional Requirements
### Feature: <Feature name>
#### REQ-001 — ...
(entries in the format of section 1, grouped by feature)

## 5. Non-Functional Requirements (business view)
Behavior-related quality expectations stated by the user, e.g. availability windows,
response-time expectations, data retention, accessibility, languages.
Same entry format (REQ-xxx). Technical realization is decided in `03-constrain`.

## 6. Out of Scope
Short pointer only: "Deferred and rejected ideas are listed in [extensions.md](extensions.md)."
Plus, if needed, behavior that is explicitly *not* part of the system and never planned
(e.g. "no multi-user support"). Deferred ideas themselves go to `spec/extensions.md`
(format: `.claude/sdd/deviations-extensions-format.md`).

## 7. Known Technical Preferences
Technical wishes or givens mentioned in the proposal or dialogue
(e.g. "should run on Java", "must integrate with system X").
These are **inputs, not decisions** — `03-constrain` decides and records them.
| ID   | Preference | Source |
|------|------------|--------|
| TP-01 |           |        |

## 8. Open Assumptions
Assumptions that could not be confirmed by the user. Every remaining entry must either be resolved or explicitly accepted by the user and then marked `— accepted by user (Q<n>)`. An entry without that marker blocks `02-analyze` and `04-validate`.

## 9. Clarification Log
| Q#  | Question (short) | Decision | Affects |
|-----|------------------|----------|---------|
| Q1  |                  |          | REQ-003, DEV-001 |
```

### Companion files written by `01-clarify`
- `spec/deviations.md` — every decision that departs from the proposal (`Kind: PROPOSAL`).
- `spec/extensions.md` — every idea discussed and deferred or rejected.
Format of both: `.claude/sdd/deviations-extensions-format.md`.

### Append-only extension by `07-evolve`
`07-evolve` never edits existing entries except setting `Status: DEPRECATED`. It appends:

```markdown
## Evolution: <Topic> (evolution-<XXX>)
Link: [proposal](evolutions/evolution-<XXX>-<topic>/proposal.md)

#### REQ-0xx — ...
- **Source:** evolution-<XXX>
- **Supersedes:** REQ-0yy   (if it changes an earlier rule)
```
New glossary terms, out-of-scope items or clarifications are appended inside this evolution section.

### Append-only extension by `08-bugfix`
Only when the defect revealed **unspecified** behavior (a violated existing requirement needs no new entry):

```markdown
## Bugfix: <Topic> (bug-<NNN>)
Link: [bug report](bugs/bug-<NNN>-<topic>/description.md)

#### REQ-0xx — ...
- **Source:** bug-<NNN>
```

---

## 3. Rules for Writing Requirements

1. **Behavior, not technology.** Describe what the system does, never how it is built. Technology goes to *Known Technical Preferences*.
2. **Unambiguous.** No vague words (*fast, simple, user-friendly, appropriate, etc.*) without concrete values. If a value is unknown, ask the user — do not invent it.
3. **Atomic.** One requirement = one capability or rule. Split if the description contains independent "and also" parts.
4. **Glossary-consistent.** Every domain term is defined in the glossary and used identically everywhere.
5. **Every clarification lands somewhere.** Each answered question appears in the Clarification Log and is reflected in at least one requirement, glossary entry, `DEV` entry (if it departs from the proposal) or `EXT` entry (if it was deferred).
6. **No invented requirements.** Only what comes from the proposal or the user's answers. Suggestions the user did not confirm stay out.

---

## 4. Self-Check Before Finishing

- [ ] All 9 sections exist (sections 6–8 may say "None").
- [ ] Every requirement has ID, Priority, Source, Status, and at least one error case where applicable.
- [ ] No vague words without concrete values.
- [ ] Every Clarification Log entry is referenced by at least one requirement or section.
- [ ] Section 8 (Open Assumptions) is empty, or the user explicitly accepted each remaining assumption.
- [ ] No technology decisions in sections 1–6.
