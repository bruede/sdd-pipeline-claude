# WHEN-THEN-SHALL Guide

Reference for `02-analyze`. Defines how acceptance criteria in `spec/acceptance_criteria.md` are written.

Downstream consumers rely on this format:
- `04-validate` audits every criterion for testability and traceability.
- `05-generate-plan`, `07-evolve`, `08-bugfix` derive test tasks from criteria.
- `06-implement` validates code against criteria and references AC IDs in tests.

---

## 1. Format

```
WHEN  [precondition: the state of the world before the action]
THEN  [trigger: the action or event that occurs]
SHALL [observable, measurable outcome]
```

| Part    | Answers                              | Example                                   |
|---------|--------------------------------------|-------------------------------------------|
| WHEN    | What is the situation beforehand?    | no active session exists                  |
| THEN    | What happens / who does what?        | the client sends `POST /api/interview/start` |
| SHALL   | What can be observed afterwards?     | return HTTP 200 with a JSON body containing a server-generated UUID `sessionId` |

- WHEN describes **state**, never the action itself. If there is no relevant precondition, describe the neutral state explicitly (e.g. "WHEN the application is running with default configuration").
- THEN describes exactly **one** trigger (user action, API call, scheduled event, incoming message, tick).
- SHALL describes the outcome; the subject (the responding component) may be named inside the SHALL part if it is not obvious from the trigger.

---

## 1a. Patterns

**Boundary pattern** — for every value with limits, write three criteria:
1. within bounds (HAPPY),
2. exactly at the boundary (EDGE),
3. beyond the boundary (ERROR).

**Error pattern** — every ERROR criterion states:
- what the system SHALL do (not only what it won't do): status/error code, message, log entry,
- whether the operation is **atomic** (all-or-nothing, no partial state) or **partial** (process what is possible, report failures — with which detail).

---

## 2. Rules

1. **One behavior per criterion.** If the SHALL part contains "and" joining two independent outcomes, split it into two criteria. (Multiple fields of one response are fine.)
2. **Observable, not implementation.** The outcome must be checkable by a test from the outside: API response, persisted data, UI element, emitted event/message, log entry with defined content, exit code, file content. Never describe internal implementation ("calls method X", "uses a HashMap", "stores in PostgreSQL via JDBC") or concrete UI layout ("clicks the blue button bottom-right" → "submits the registration form").
3. **Measurable – no vague words.** Forbidden without a number or exact value: *fast, quickly, user-friendly, appropriate, correctly, properly, reasonable, efficient, secure, robust, etc.* Use exact values, units, limits, status codes, error codes, message texts.
4. **SHALL only.** Do not use *should, may, will, can, might*. Present tense, active voice.
5. **Consistent terminology.** Use exactly the domain terms used in `spec/requirements.md`. Do not introduce synonyms.
6. **Traceability.** Every criterion references at least one requirement (`Covers: REQ-xxx`). Every requirement is covered by at least one criterion.
7. **Coverage per requirement.** At minimum:
   - one `HAPPY` path,
   - one `ERROR` case (invalid input, missing permission, dependency failure),
   - relevant `EDGE` cases: boundaries (0, 1, max, max+1), empty/null, duplicates, concurrency, timeouts, unusual encodings.
8. **Stable IDs.** IDs are global (`AC-001`, `AC-002`, ...), never renumbered and never reused.
   - Obsolete criterion: keep it, add `Status: DEPRECATED`.
   - Changed behavior (via `07-evolve` / `08-bugfix`): new criterion with `Supersedes: AC-0xx`; mark the old one `DEPRECATED`.
9. **No technology decisions.** Criteria describe behavior. Technology choices belong in `spec/constraints.md` (`03-constrain`).

---

## 3. File Structure of `spec/acceptance_criteria.md`

```markdown
# Acceptance Criteria

## Feature: <Feature name> (REQ-001, REQ-002)

### AC-001 — <Short title>
- **Type:** HAPPY | ERROR | EDGE
- **Covers:** REQ-001
- **Test level:** unit | integration | e2e
- **Status:** ACTIVE | DEPRECATED
- **Supersedes:** – | AC-0xx

WHEN  ...
THEN  ...
SHALL ...

---

## Coverage Matrix

| Requirement | Acceptance Criteria          |
|-------------|------------------------------|
| REQ-001     | AC-001, AC-002, AC-003       |
| REQ-002     | AC-004, AC-005               |
```

The coverage matrix at the end is mandatory and must be updated whenever criteria are added.

Optional, only while points are open: a section `## Open Points for 04` after the coverage matrix — one line per point (`- REQ-NNN: <question> → <user's answer>`). It records clarifications that would change a requirement; `04-validate` resolves them and removes the section.

---

## 4. Examples

**Bad**

| Criterion | Problem |
|-----------|---------|
| `WHEN the user logs in THEN the system SHALL work correctly and be fast.` | WHEN is an action, not a state; "correctly"/"fast" not measurable; no requirement reference. |
| `... SHALL load all configurations AND initialize the cache AND connect to the database` | Compound outcome — split into three criteria. |
| `... SHALL store data in PostgreSQL using JDBC` | Prescribes implementation. Better: "SHALL persist the data such that it is returned unchanged after an application restart". |

**Good**
```
### AC-014 — Login with valid credentials
- **Type:** HAPPY
- **Covers:** REQ-005
- **Test level:** integration
- **Status:** ACTIVE
- **Supersedes:** –

WHEN  a registered user with username `alice` exists and is not locked
THEN  the client sends `POST /auth/login` with the correct username and password
SHALL respond within 500 ms with HTTP 200 and a JSON body containing a non-empty `accessToken` that expires after 24 hours
```

```
### AC-015 — Login with wrong password
- **Type:** ERROR
- **Covers:** REQ-005
- **Test level:** integration
- **Status:** ACTIVE
- **Supersedes:** –

WHEN  a registered user with username `alice` exists and is not locked
THEN  the client sends `POST /auth/login` with a wrong password
SHALL respond with HTTP 401 and error code `AUTH_INVALID_CREDENTIALS`, without revealing whether the username exists
```

```
### AC-031 — CSV row with missing required field
- **Type:** ERROR
- **Covers:** REQ-012
- **Test level:** unit
- **Status:** ACTIVE
- **Supersedes:** –

WHEN  a CSV import file contains a row with an empty `orderId` field
THEN  the import process reaches that row
SHALL skip the row, log a WARN entry with the row number and field name, and continue with the remaining rows (partial processing)
```

---

## 5. Self-Check Before Finishing

- [ ] Every criterion follows the WHEN (precondition) / THEN (trigger) / SHALL (outcome) format.
- [ ] Boundary pattern applied to every limited value; every ERROR criterion states atomic vs. partial behavior.
- [ ] No forbidden vague words without exact values.
- [ ] Every criterion has Type, Covers, Test level, Status.
- [ ] Every requirement appears in the coverage matrix with ≥1 HAPPY and ≥1 ERROR criterion.
- [ ] IDs are sequential, unique, and no existing ID was changed.
