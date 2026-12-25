# Deviations & Extensions Format Guide

Shared reference for the two append-only decision logs in `spec/`:

| File                  | Purpose | Created by | Appended by | Read by |
|-----------------------|---------|------------|-------------|---------|
| `spec/deviations.md`  | Deliberate departures from the proposal or from a constraint | `01-clarify` | `03-constrain`, `07-evolve`, `08-bugfix` | all later phases |
| `spec/extensions.md`  | Ideas discussed but deliberately deferred (out of scope) | `01-clarify` | `01-clarify`, `07-evolve` | `02`–`08` (must NOT be implemented) |

Both files always exist after `01-clarify`, even if empty (then they contain the header and "*None.*").

---

## 1. `spec/deviations.md`

### Kinds
| Kind         | Meaning | Typical author |
|--------------|---------|----------------|
| `PROPOSAL`   | The clarified requirements deliberately differ from `proposal.md` (or an evolution proposal), or a stated technical preference is overridden. | `01-clarify`, `07-evolve`, `03-constrain` (when the user overrides a stated technical preference) |
| `CONSTRAINT` | A deliberate, approved exception to a rule in `spec/constraints.md`. | `07-evolve`, `08-bugfix`, `03-constrain` in evolution mode; any skill after an explicit user decision (`CLAUDE.md` § 2.3) |

A `CONSTRAINT` deviation is only written after the user explicitly approved the exception in the dialogue.

### Entry format
```markdown
## DEV-<NNN>: <Short title>
- **Kind:** PROPOSAL | CONSTRAINT
- **Status:** ACTIVE | REVOKED
- **Date:** YYYY-MM-DD
- **Source:** clarification Q<n> | evolution-<XXX> | epic-NN | bug-<NNN>
- **Affects:** REQ-xxx, AC-xxx, C-XXX-NNN, epic-NN

**Original:**
> <short quote from proposal.md or the constraint text>

**Now:**
<what applies instead — concrete and unambiguous>

**Reason:**
<why the deviation was decided>

**Scope:** <global | limited to …>   (CONSTRAINT kind only)
```

### Rules
1. IDs `DEV-001`, `DEV-002`, ... global, sequential, never reused.
2. Append-only. Entries are never deleted or rewritten; a withdrawn deviation gets `Status: REVOKED` plus a new line `**Revoked by:** DEV-xxx / reason`.
3. Every deviation is reflected in the affected documents: a `PROPOSAL` deviation in `requirements.md` (`Source` / `Supersedes`), a `CONSTRAINT` deviation is referenced in the Epic plan (`spec_refs.deviations`).
4. Entries are ordered by ID (no out-of-order insertion).

### File skeleton
```markdown
# Deviations

Deliberate departures from the proposal (`PROPOSAL`) or from technical constraints (`CONSTRAINT`).
Append-only. See `.claude/sdd/deviations-extensions-format.md`.

---

## DEV-001: ...
```

---

## 2. `spec/extensions.md`

### Entry format
```markdown
## EXT-<NNN>: <Short title>
- **Status:** DEFERRED | PROMOTED | REJECTED
- **Date:** YYYY-MM-DD
- **Source:** proposal | clarification Q<n> | evolution-<XXX>
- **Promoted to:** – | evolution-<XXX> / epic-NN

**Summary:**
<what the idea is, 1–4 sentences>

**Why deferred:**
<reason it is not part of the current scope>

**Required changes (when implemented):**
1. <rough impact: components, endpoints, data model>

**Reserved hooks:** <names, enum values, config keys already reserved for it — or "none">
```

### Rules
1. IDs `EXT-001`, `EXT-002`, ... global, sequential, never reused.
2. **Nothing listed with `Status: DEFERRED` may appear in acceptance criteria, constraints or Epic plans.** `04-validate` checks this.
3. When an extension is implemented via `07-evolve`, set `Status: PROMOTED` and fill `Promoted to`. The new requirements reference the extension (`Source: evolution-<XXX>`, mentioning `EXT-NNN`).
4. An idea the user explicitly does not want at all is recorded as `REJECTED`, so it is not proposed again.
5. Append-only; entries are never deleted.

### File skeleton
```markdown
# Planned Extensions

Features and ideas that were discussed but are intentionally out of scope.
Items with Status DEFERRED MUST NOT be implemented. Append-only.
See `.claude/sdd/deviations-extensions-format.md`.

---

## EXT-001: ...
```

---

## 3. Self-Check

- [ ] Both files exist with the skeleton header.
- [ ] Every entry has all fields; IDs sequential and unique.
- [ ] Every user decision that departs from the proposal → `DEV` (`PROPOSAL`).
- [ ] Every idea discussed and postponed → `EXT` (`DEFERRED`); explicitly unwanted → `EXT` (`REJECTED`).
- [ ] No `DEFERRED` extension leaked into requirements, acceptance criteria, constraints or plans.
