# Git Preflight Guide

Shared reference. **Every skill that writes files runs `spec-tools preflight` as its very first step**, before reading specs in depth or writing anything. Read-only phases (e.g. `08-bugfix` Phase 1 analysis) skip it until they start writing.

Responsibilities:
- **Claude:** runs tests, creates/switches epic branches, commits.
- **User:** merges epic branches into the default branch and pushes. Claude never merges, never pushes, never force-anything, never deletes branches.

Notation: `<default>` = `main` if it exists, otherwise `master`.

---

## 1. Running the Preflight — one call

All checks are done by one deterministic call (via the Bash tool):

```bash
python .claude/sdd/spec-tools preflight <skill> [evolution-NNN | bug-NNN]
```

`<skill>` is the running skill (e.g. `03-constrain`, `06-implement`); the second argument names the evolution or bug the skill works on, if any. The tool only reads; it prints `RESULT:` plus details and never changes anything.

What it checks: git repository and default branch (C1), uncommitted changes (C2), completed Epics not merged into `<default>` — status read **from each unmerged `epic/*` branch itself** (C3), unpushed commits on `<default>` (C4, reminder only), the correct branch for the skill, and for `06-implement` the active Epic and an interrupted task.

| Result | Meaning | What you do |
|--------|---------|-------------|
| `OK` | Everything fine. | Continue with the skill. Relay any `note:` lines (e.g. unpushed commits) as a short reminder. |
| `SWITCH` | The skill must run on another branch and the switch is safe (clean tree): `06-implement` on `<default>` → the active Epic's branch; a planning skill on a running Epic's branch → `<default>` (the Epic branch stays untouched). | Run the printed `git switch` command, report the switch, continue. |
| `RESUME` | Uncommitted changes exist, but all belong to this skill: an interrupted earlier run, the user's own intake files (planning skills), or the interrupted task (`06`). | Planning skills: tell the user which files were found, continue, and include them in this skill's commit. `06`: follow § 3a with the printed `task:`. |
| `STOP` | Something the user must decide: foreign uncommitted changes, wrong branch, completed Epic not merged (§ 4), no repository. | Do not write, branch or commit anything. Explain the `reason:` in German, show the printed `commands:` as copy-ready blocks (never run merge/push yourself), wait. After the user's answer, run the preflight again. |

If `RESULT: STOP` says "not a git repository": ask whether to run the printed `git init` commands; run them only after a yes. Uncommitted foreign changes: ask the user to commit, stash or discard them — never do it yourself.

---

## 2. Planning Skills — `01`–`05`, `07`, `08`

Planning always happens on the default branch, so that new plans start from the merged state of all previous Epics. On a running (not complete) Epic's branch the preflight returns `SWITCH` to `<default>`; on any other branch it stops.

After writing the planning artifacts: commit the skill's files on `<default>` (commit message defined by the skill), including files reported as `own:` by a `RESUME` result.

---

## 3. Implementation Skill — `06-implement`

The preflight determines the active Epic (rules in `.claude/sdd/epic-format.md` § Active Epic selection) and its branch `epic/NN-<slug>`; it returns `SWITCH` with the command to create or switch to it.

Commit rules:

1. **After each task** whose validation passed: set it to `COMPLETE` in the status file and create a WIP commit containing the task's files and the status file (`wip(epic-NN): task-N.M <task name>`). Stage only the task's files and the status file — never `git add .`.
2. On a checkpoint approval (`APPROVED` / `APPROVED WITH NOTES`): run the test command from `spec/constraints.md`; only if it passes, update the checkpoint line in the status file and create the checkpoint commit. Revisions after `REVISE` are committed as additional commits. History is never rewritten (no amend, no rebase, no squash).
3. On Epic completion: set the Epic to `COMPLETE` in its status file, commit it (and, for a bugfix Epic, `spec/bugs/bug-NNN-*/description.md`) on the epic branch, then show the merge/push commands (section 5) and the reminder that the next planning or implementation step will stop until the merge is done.

### 3a. Resume Mode (after an interrupted session)

Ordering rule that makes resuming possible: a task is set to `IN_PROGRESS` in the status file **before** any code is touched, and to `COMPLETE` (plus WIP commit) **immediately** after its validation passed.

The preflight returns `RESUME` with `task: task-N.M` when all uncommitted changes are files of the current phase's tasks or the status file, and the task can be identified:
- the single `IN_PROGRESS` task;
- after a crash between code change and status update: the next `NOT_STARTED` task whose `files` contain the changes;
- `task-N.M (REVISE)`: a `COMPLETE` task whose files changed while the phase checkpoint is `PENDING` (interrupted revision);
- `task-N.M (BLOCKED)`: a blocked task in the current phase — returned even on a clean tree; handled by `06-implement` § 1a, not by the procedure below.

Anything else is `STOP`.

Procedure:
1. Report (in German): last completed task (= last WIP commit), the interrupted task from the preflight, `git diff --stat`.
2. Run the test command from `spec/constraints.md` to confirm the completed tasks are still green.
3. Ask via dialog:
   - "Ab task-N.M weitermachen (Recommended)" — inspect the partial changes, finish the task (or the revision), validate (retry counter starts at 0), commit.
   - "task-N.M verwerfen und neu beginnen" — **only after an explicit confirmation**, restore exactly the files of that task (`git restore -- <files>`; delete files the task newly created), then start the task from scratch.
4. Log the event in the status file's Revision & Block Log with Kind `RESUME`.


---

## 4. Hard Stop for Unmerged Epics (C3)

When the preflight reports `HARD STOP` for one or more Epics that are `COMPLETE` on their branch but not merged into `<default>`:

1. Do not write, branch or commit anything.
2. Tell the user (in German) which Epic(s) and branch(es) are affected.
3. Show the printed commands (format: section 5) for each branch.
4. Stop and wait. When the user says the merge is done, re-run the complete preflight from the start.

There is no "continue anyway" path. If the user deliberately wants to stack Epics, they merge first.

**Squash or rebase merges** (e.g. via a pull request) are not recognized by git as merged, so the stop persists. After such a merge the user deletes the local branch themselves — show the command, never run it:

```bash
git branch -D epic/NN-<slug>
```

---

## 5. Command Blocks Shown to the User

Use the project's test command from `spec/constraints.md` § Build & Test Commands.

```bash
<test command> && git switch <default> && git merge --no-ff epic/NN-<slug> -m "chore: merge epic-NN <title>"
git push origin <default>
```

Show them as copy-ready blocks; never execute them.

---

## 6. Commit Message Conventions

| Situation | Message |
|-----------|---------|
| Planning (05) | `docs: generate initial epic plans (epic-01..epic-NN)` |
| Spec phases (01–04) | `docs(spec): <phase> — <short summary>` |
| Evolution (07) | `docs: plan evolution-XXX <topic> as epic-NN` |
| Bugfix plan (08) | `docs: plan bugfix epic-NN <topic>` |
| Task done (06) | `wip(epic-NN): task-N.M <task name>` |
| Revision after REVISE (06) | `fix(epic-NN): revise task-N.M — <short summary>` |
| Checkpoint (06) | `checkpoint: complete phase-N of epic-NN` |
| Epic completion (06) | `chore: mark epic-NN as COMPLETE` |

Commit messages are in English.
