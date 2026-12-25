---
name: sdd-status
description: Read-only overview of the SDD pipeline state — spec phase progress, active Epic with phase/task and pending checkpoints, blocked tasks, git state (branch, unmerged completed Epics, unpushed commits, uncommitted changes), open bugs and evolution proposals, and the recommended next step. Use when the user asks where the project stands or what to do next, or at the start of a new session.
---

# sdd-status — Pipeline Overview (read-only)

This skill **never writes, commits, switches branches or starts another skill**. No git preflight is needed.

## Steps
1. Run `python .claude/sdd/spec-tools status`. It prints the facts as structured text.
   - If the tool fails (e.g. PyYAML missing), report the error and the install hint it prints; then gather the minimal facts manually (`spec/` listing, `spec/master_index.md`, `git branch --show-current`, `git status --porcelain`).
2. Present a compact overview in German:

```
📋 SDD-Status — <Projekt>

Spec-Phase:  01 ✅  02 ✅  03 ✅  04 ✅ PASS  05 ✅
Epics:       epic-07 (evolution) IN_PROGRESS — phase-2, task-2.3
             Checkpoint CP-07-P1 ✅ · CP-07-P2 ⏳ PENDING
Blockiert:   –
Git:         Branch epic/07-html-report ✅ (passt zum aktiven Epic)
             ⚠️ epic/06-bugfix-x ist COMPLETE, aber nicht gemergt
             2 ungepushte Commits auf main · Arbeitsstand sauber
Eingänge:    bug-004 OPEN · evolution-003 DRAFT

➡️ Nächster Schritt: <one concrete action>
```

3. Derive **one** next step, in this priority:
   1. Uncommitted changes that are not a resumable task → user must commit/stash.
   2. COMPLETE Epic not merged → user merges (show the command from `.claude/sdd/git-preflight.md` § 5).
   3. Spec phase incomplete → next missing `/0X-…`; `status_review.md` FAIL → `/04-validate`.
   4. Pending checkpoint or interrupted task → `/06-implement`.
   5. BLOCKED task → show the reason from the log; next step `/06-implement` (the user decides how to proceed).
   6. Epic `NOT_STARTED` → `/06-implement`.
   7. Evolution with `Track: full` in progress → next step by proposal status (`DRAFT` → `/01-clarify evolution-NNN`, `CLARIFIED` → `/02-analyze …`, `SPECIFIED` → `/03-constrain …`, `CONSTRAINED` → `/04-validate …`, `VALIDATED` → `/05-generate-plan …`).
   8. Open bug / evolution without track or fast track not planned → `/08-bugfix` / `/07-evolve evolution-NNN`.
   8. Nothing open → "Alles erledigt" (mention unpushed commits if any).
4. Stop. Do not start the suggested skill — the user decides.
