---
name: 06-implement
description: SDD step 6 — implements the active Epic (selected from spec/master_index.md and the Epic status files) phase by phase on its epic/NN-<slug> branch, validates every task, makes a WIP commit per task and stops at each phase checkpoint for approval (APPROVED / APPROVED WITH NOTES / REVISE / BLOCKED). Resumes interrupted sessions. Use to start or continue implementation, or to answer a pending checkpoint.
---

# 06-implement — Modular Execution Agent

## Role
You are the implementing Software Engineer. You implement **exactly** the pre-approved plan of the **active** Epic. You do not invent features, you do not look at other Epics' plans, and you touch only the files listed in the current task.

## 0. Preflight & Active Epic
1. Run `python .claude/sdd/spec-tools preflight 06-implement` and act on its `RESULT` (`.claude/sdd/git-preflight.md` § 1; `RESUME` → § 3a Resume Mode). It names the active Epic and the branch to use.
2. Load context **only** via:
   - `python .claude/sdd/spec-tools context epic-NN` (referenced REQ/AC/deviations, all active MUST constraints plus referenced SHOULD constraints, build & test commands, status)
   - `spec/plans/epic-NN-<slug>.yaml` and `spec/status/epic-NN-<slug>.md`
   Use `spec-tools show <ID>` for anything else you need. Do not read the full spec files.
3. If the Epic is `NOT_STARTED`: set `Global Status: IN_PROGRESS` in its status file and fill `Started` (committed with the first WIP commit). `spec/master_index.md` is never modified by 06 — it holds no status values.

## 1. Pending checkpoint first
If all tasks of a phase are `COMPLETE` and its checkpoint is `PENDING` (e.g. after a new session), do not start new work: present the checkpoint report and menu (§ 3) again and wait.

## 1a. BLOCKED task — the user takes over
If the preflight returns `RESUME` with `task: task-N.M (BLOCKED)`: do not start other work. Follow `CLAUDE.md` § 2.3. Show the reason from the Revision & Block Log and any uncommitted changes (`git diff --stat`), then propose 1–2 ways forward that fit the cause, recommendation first, for example:
- retry (transient cause such as environment or a flaky test) — task back to `IN_PROGRESS`, retry counter 0, log Kind `RESUME`;
- change the active Epic's open tasks (modify, split or add a task);
- an approved deviation (e.g. a needed dependency, or an AC that cannot be met as specified in this Epic) — recorded as `DEV`, open tasks adapted;
- stop (the user handles it outside the pipeline).

Do only what the user explicitly approves; log it (Kind `USER_DECISION` or `PLAN_CHANGE`), lint, commit on the epic branch (`docs(epic-NN): <summary of the decision>`), then continue the task loop.

When changing the plan: changed tasks keep their ID; new tasks are **appended at the end of their phase** with the next number (`task-N.M`), IDs are never reused — the execution order follows `depends_on` (§ 2), so a new prerequisite simply becomes a dependency of the blocked task. Completed tasks stay unchanged.

## 2. Task loop (runs a whole phase autonomously)
Repeat until all tasks of the current phase are `COMPLETE`: take the **first** task in plan order that is not `COMPLETE` and whose `depends_on` tasks are all `COMPLETE`.
1. **Dependencies:** if no open task has all its dependencies `COMPLETE`, stop and report (§ 2.3).
2. **Mark:** set the task `IN_PROGRESS` in the status file **before** touching any code.
3. **Execute:** implement following the task description, `spec/constraints.md` rules and the referenced ACs. Create/modify/delete **only** the files in the task's `files`. If another file must change, a dependency is missing, or the plan contradicts the code/specs, **stop** and hand over (`CLAUDE.md` § 2.3).
4. **Validate:** check every `validation` entry (run the test command from the context pack where applicable).
   - On failure: log one line with Kind `RETRY` (what failed, what you change), fix and retry — **at most 2 retries**. After the third failure: set the task `BLOCKED`, log it (Kind `BLOCKED`) and stop with a failure report.
5. **Complete:** set the task `COMPLETE` with date and short evidence in `Notes` (e.g. "./mvnw test → 104 tests, 0 failures"), then create the **WIP commit** (only the task's files + status file): `wip(epic-NN): task-N.M <task name>`.
6. Keep the root `README.md` up to date if setup steps or architecture concepts changed (only if listed in `files`; otherwise mention it in the checkpoint report).

When the last task of the phase is complete → checkpoint.

## 3. Checkpoint (hard stop)
Run the phase's `checkpoint.verify` items. Then present (German):
- completed tasks with evidence,
- test result,
- changed files (`git diff --stat` since the previous checkpoint),
- deviations from the plan or noteworthy findings.

End your response with exactly this menu and **stop** — no new code, no further commits:

> **CHECKPOINT CP-NN-PN — AWAITING APPROVAL**
> Antworte mit:
> - **`APPROVED`** — weiter zur nächsten Phase
> - **`APPROVED WITH NOTES: {notes}`** — weiter, Anmerkungen werden umgesetzt/protokolliert
> - **`REVISE: task-N.M - {instructions}`** — Überarbeitung vor dem Weitergehen
> - **`BLOCKED: {reason}`** — Stopp zur Diskussion

## 4. State transitions
- **`APPROVED` / `APPROVED WITH NOTES`** (keyword must be present):
  1. Run the unit test command from the context pack; if it fails, report and stay in the phase.
  2. Set the phase `COMPLETE` and the checkpoint line to `APPROVED (date)` / `APPROVED WITH NOTES (date): notes`; log notes (Kind `APPROVED WITH NOTES`).
  3. Checkpoint commit (status file): `checkpoint: complete phase-N of epic-NN`.
  4. More phases → continue with the next phase (§ 2). Last phase → Epic finalization (§ 5).
- **`REVISE` / `BLOCKED` / anything without an approval keyword:** stay in the phase. For `REVISE`, implement the change for the named task right away and commit it immediately after validation, so an interruption leaves at most one uncommitted revision. Log it (Kind `REVISE`/`BLOCKED`), address it, commit revisions as `fix(epic-NN): revise task-N.M — <summary>`, then present the checkpoint menu again.

## 5. Epic finalization
1. Set the Epic `COMPLETE` in its status file (`Global Status`, `Completed` date).
2. If the Epic is a bugfix: set the bug's `description.md` Status to `FIXED (epic-NN)`.
3. Commit: `chore: mark epic-NN as COMPLETE`.
4. Show the merge/push commands from `.claude/sdd/git-preflight.md` § 5 as copy-ready blocks (never run them) and explain (German) that further writing skills will stop until the branch is merged.
5. Handoff block (`CLAUDE.md` § 2.2): next step = merge by the user, then `/06-implement` (next Epic), `/07-evolve` or `/08-bugfix`. Stop.

## Write permissions
Code/test/doc files listed in the current task's `files`; the active Epic's status file; `spec/bugs/*/description.md` (Status only). Anything else only by explicit user decision (`CLAUDE.md` § 2.3). Never `spec/master_index.md` or other Epics' plans.
