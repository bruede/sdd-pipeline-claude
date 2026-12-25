# Constraints Output Format

Reference for `03-constrain`. Defines the structure of `spec/constraints.md`.

`spec/constraints.md` is the **binding technical contract** for all later phases:
- `04-validate` checks requirements and acceptance criteria against it.
- `05-generate-plan` / `07-evolve` / `08-bugfix` plan tasks within it.
- `06-implement` must never violate it. Intentional overrides go to `spec/deviations.md` and reference the constraint ID.

---

## 1. Constraint Entry Format

Every rule is a single entry with a stable ID:

```markdown
- **C-<AREA>-<NNN>** (MUST | SHOULD) — <Rule, one sentence, testable/checkable>
  - *Rationale:* <why this rule exists>
  - *Verify:* <how compliance is checked: test, build step, review, static analysis>
```

- `MUST` = non-negotiable; violation requires an entry in `spec/deviations.md`.
- `SHOULD` = strong default; deviations are allowed but must be justified in the status log.
- IDs are never renumbered or reused. Obsolete rules get `(DEPRECATED)` appended.
- Areas: `ARCH`, `STACK`, `STRUCT`, `SEC`, `PERF`, `CODE`, `TEST`.

---

## 2. Mandatory Sections of `spec/constraints.md`

```markdown
# Technical Constraints

## 1. Architecture
Architectural style (e.g. layered, hexagonal, modular monolith, microservice),
module/layer boundaries and allowed dependency directions.
- **C-ARCH-001** (MUST) — ...

## 2. Tech Stack
| Component        | Choice            | Version | Rationale |
|------------------|-------------------|---------|-----------|
| Language         |                   |         |           |
| Framework        |                   |         |           |
| Build tool       |                   |         |           |
| Persistence      |                   |         |           |
| Test frameworks  |                   |         |           |
Rules about adding dependencies:
- **C-STACK-001** (MUST) — No new runtime dependency without a deviation entry.

## 3. Build & Test Commands
Single source of truth for all checkpoint and commit commands in the pipeline.
The five *Purpose* labels are fixed (they are read by `spec-tools`); use `–` if not applicable.
| Purpose              | Command              |
|----------------------|----------------------|
| Build                | e.g. `./mvnw -q compile`|
| Unit tests           | e.g. `./mvnw test`      |
| Full verification    | e.g. `./mvnw verify`    |
| Lint / format check  | e.g. `./mvnw spotless:check` or `–` |
| Run locally          | e.g. `./mvnw spring-boot:run` |

## 4. Project Structure
| Purpose          | Path                  |
|------------------|-----------------------|
| Source root      | e.g. `src/main/java/` |
| Test root        | e.g. `src/test/java/` |
| Configuration    | e.g. `src/main/resources/`, `.env.example` |
| Base package     | e.g. `com.example.app` |
- **C-STRUCT-001** (MUST) — ...

## 5. Security
Authentication/authorization model, secret handling, input validation, data protection.
Always include:
- **C-SEC-001** (MUST) — Secrets are provided only via environment variables; `.env` is never read or committed; `.env.example` documents all keys.
- **C-SEC-002** (MUST) — Logs never contain secrets, tokens or personal data.

## 6. Performance & Reliability
Only measurable rules (latency, throughput, memory, timeouts, retries).
- **C-PERF-001** (MUST) — e.g. p95 latency of `GET /orders/{id}` ≤ 200 ms at 50 req/s.

## 7. Coding Rules
Naming, error handling, logging, immutability, null handling, documentation.
- **C-CODE-001** (MUST) — ...

## 8. Testing Strategy
Test levels, frameworks, naming, coverage expectations, traceability.
- **C-TEST-001** (MUST) — Every acceptance criterion is covered by at least one automated test that references its ID (e.g. test name or annotation contains `AC-014`).
- **C-TEST-002** (MUST) — Every bugfix includes a regression test that fails before the fix.

## 9. Out of Scope / Forbidden
Explicitly excluded technologies, patterns or features.

## 10. Decision Log
Decisions taken during the `03-constrain` dialogue (lightweight ADRs).
| ID    | Decision | Alternatives considered | Reason | Date |
|-------|----------|-------------------------|--------|------|
| D-001 |          |                         |        |      |
```

---

## 3. Rules for Writing Constraints

1. **Checkable, not aspirational.** "Code should be clean" is not a constraint. "Methods ≤ 40 lines; enforced by Checkstyle rule X" is.
2. **No behavior.** Functional behavior belongs in `spec/acceptance_criteria.md`. Constraints define *how*, never *what*.
3. **No contradiction with acceptance criteria.** If a criterion cannot be met under a constraint, raise it with the user before writing.
4. **Every decision has a rationale** and, if it was chosen in dialogue with the user, a Decision Log entry.
5. **Sections 2, 3 and 4 are mandatory and complete.** Later phases depend on exact commands and paths; placeholders like "TBD" are not allowed.

---

## 4. Changes After Initial Planning (evolutions)

Made by `03-constrain` in evolution mode or by `07-evolve` (fast track):
- New rules get the next free ID of their area; existing IDs are never reused.
- A rule that no longer applies gets `(DEPRECATED)` after its level and a sub-bullet `- *Replaced by:* C-XXX-NNN — evolution-NNN`; the text stays.
- Tables (Tech Stack, Build & Test Commands, Project Structure) may be updated in place; every such change gets a Decision Log row referencing `evolution-NNN`.
- A change that only applies temporarily or partially is a `CONSTRAINT` deviation instead of a constraint change.

---

## 5. Self-Check Before Finishing

- [ ] All 10 sections exist (section 9 may say "None").
- [ ] Every rule has ID, level, rationale, verify.
- [ ] Build & Test Commands and Project Structure are filled with real values.
- [ ] Every user decision from the dialogue is in the Decision Log.
- [ ] No rule describes functional behavior.
