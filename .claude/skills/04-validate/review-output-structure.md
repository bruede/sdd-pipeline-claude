# Review Output Structure

Reference for `04-validate`. Defines how the specification audit is performed and reported.

Audited files:
- `spec/requirements.md`
- `spec/acceptance_criteria.md` (against `02-analyze/when-then-shall-guide.md`)
- `spec/constraints.md` (against `03-constrain/constraints-output-format.md`)
- `spec/deviations.md` and `spec/extensions.md` (against `.claude/sdd/deviations-extensions-format.md`)
- `spec/proposal.md` (as baseline for deviation checks)

---

## 1. Audit Categories

Check every category. Each issue is assigned exactly one category.

| Category        | What is checked |
|-----------------|-----------------|
| CONSISTENCY     | Contradictions between or within requirements, criteria and constraints; conflicting terms, numbers, states. |
| COMPLETENESS    | Missing behavior, missing error handling, missing edge cases, undefined states, open TBDs. |
| TRACEABILITY    | Requirements without criteria; criteria without requirements; broken references; coverage matrix out of date. |
| TESTABILITY     | Criteria that are vague, not observable, not measurable, or combine multiple behaviors. |
| ARCHITECTURE    | Criteria or requirements that violate a constraint; constraints that make a requirement impossible. |
| SECURITY        | Missing authn/authz rules, secret handling, input validation, data protection. |
| DEVIATIONS      | Every difference between proposal and requirements is recorded as a `PROPOSAL` deviation; every deviation is applied consistently in requirements, criteria and constraints. |
| EXTENSIONS      | Nothing with `Status: DEFERRED` or `REJECTED` in `extensions.md` appears in requirements, criteria or constraints. |
| FORMAT          | Violations of any guide (requirements, WHEN-THEN-SHALL, constraints, deviations/extensions): IDs, mandatory sections, fields. |

---

## 2. Severity Definitions

| Severity | Definition | Typical examples |
|----------|------------|------------------|
| **BLOCKER** | Implementation is impossible, or would certainly produce a wrong system. | Two requirements contradict each other; a criterion contradicts a MUST constraint; core behavior undefined; build/test commands missing. |
| **MAJOR** | Implementation is possible but likely wrong, incomplete or unverifiable. | Requirement without any criterion; criterion not testable; missing error case for an external dependency; ambiguous domain term affecting behavior. |
| **MINOR** | Quality issue without behavioral impact. | Inconsistent wording, duplicate criteria, missing rationale, formatting/ID gaps. |

When in doubt between two levels, choose the higher one.

---

## 3. Verdict Rules

| Verdict | Condition |
|---------|-----------|
| `PASS`  | No issues of any severity. |
| `FAIL`  | At least one issue (BLOCKER, MAJOR or MINOR). Every issue must be resolved before the pipeline may continue to `05-generate-plan`. |

Severity does not change the verdict; it only defines the order of resolution (see section 5).

---

## 4. Report File & Format

The report is written to **`spec/status_review.md`** (in English) and committed with the resolved spec files.

Lifecycle:
1. **Initial audit** → write the report with all issues `Status: OPEN`.
2. **Resolution loop** → after each decision, set the issue to `RESOLVED — <decision>` in the file.
3. **Re-audit** → overwrite the header (date, verdict, summary, traceability, coverage tables) with the final state. Resolved issues stay in the report as history.
4. `05-generate-plan` may only start if `spec/status_review.md` contains `## Verdict: PASS`.
5. The file documents the initial specification baseline. `07-evolve` and `08-bugfix` do not modify it.

**Evolution mode:** the same format and lifecycle, but written to `spec/evolutions/evolution-NNN-<topic>/review.md`, with the audit scope defined in `.claude/sdd/evolution-mode.md` § 4. `05-generate-plan` in evolution mode requires `## Verdict: PASS` in that file.

```markdown
# Specification Review — <YYYY-MM-DD>

- **Documents reviewed:** requirements.md, acceptance_criteria.md, constraints.md, deviations.md, extensions.md, proposal.md
- **Audit runs:** 1 (initial) | 2+ (re-audits after resolution)

## Verdict: PASS | FAIL

## Summary
| Severity | Count |
|----------|-------|
| BLOCKER  | 0     |
| MAJOR    | 0     |
| MINOR    | 0     |

## Traceability Check
- Requirements without criteria: REQ-xxx, ... | none
- Criteria without requirement: AC-xxx, ... | none
- Requirements without ERROR criterion: REQ-xxx, ... | none

## Deviation Coverage
| Deviation | Kind | Applied in requirements | Applied in criteria | Applied in constraints | Contradictions |
|-----------|------|-------------------------|---------------------|------------------------|----------------|

## Extension Leak Check
| Extension | Status | Found in requirements? | Found in criteria? | Found in constraints? |
|-----------|--------|------------------------|--------------------|-----------------------|

## Issues

### BLOCKER

#### V-001 — <Short title>
- **Category:** CONSISTENCY
- **Location:** `spec/requirements.md` › REQ-004; `spec/acceptance_criteria.md` › AC-012
- **Problem:** <what is wrong, one or two sentences>
- **Evidence:** "<short quote A>" vs. "<short quote B>"
- **Impact:** <what would go wrong in implementation>
- **Resolution options:**
  - **A:** <concrete change>
  - **B:** <concrete change>
- **Status:** OPEN | RESOLVED — <decision taken, file(s) changed>

### MAJOR
...

### MINOR
...
```

Issue IDs (`V-001`, ...) are numbered sequentially within one review run.

---

## 5. Resolution Loop Rules

1. Resolve issues in order of severity: all BLOCKER, then MAJOR, then MINOR.
2. Present exactly one issue at a time (in German), with its resolution options; wait for the user's decision.
3. Apply the decision only to the file(s) named in **Location**, following the respective guide (IDs stay stable).
4. Mark the issue `RESOLVED` with the decision.
5. After the last issue: re-run the audit on the changed files to make sure no new contradictions were introduced. If new issues appear, resolve them with the same loop. Only when the re-audit finds zero issues, output the final verdict `PASS`.
