# SDD-Pipeline for Claude Code

Spec-Driven Development pipeline as a project template for **Claude Code**: requirements are clarified and specified first, split into small Epics, and implemented phase by phase with checkpoints — every step as a Claude skill.

> This README describes the template itself. It is **not** copied into your project.

## Contents

| Path | Purpose |
|------|---------|
| `CLAUDE.md` | Global rules: pipeline flow, routing, write permissions, git, dialog pattern, security |
| `.claude/skills/01-clarify` … `08-bugfix`, `sdd-status`, `sdd-retro` | The 10 skills (`SKILL.md` + phase-specific format guides) |
| `.claude/sdd/` | Shared guides (epic format, deviations/extensions, intake, git preflight) and `spec-tools/` |
| `.claude/settings.json` | Permissions: secrets and destructive git commands denied; git basics, wrappers and spec-tools allowed |
| `spec/README.md` | Structure of the spec workspace |
| `.env.example` | Example of a non-secret configuration template |
| `.gitignore` | Keeps spec-tools bytecode, local secrets and the retro backlog out of git |
| `.gitattributes` | Normalizes line endings to LF, so diffs stay stable across Windows, macOS and Linux |

## New project from the template

On GitHub, choose **Use this template → Create a new repository**, clone it, then continue with steps 2, 3 and 5 below (the template is already committed). Replace this README with your project's README once the project takes shape (`06-implement` keeps it up to date).

## Installation into an existing project

1. Copy `CLAUDE.md`, `.claude/`, `spec/`, `.gitignore` and `.gitattributes` into the project root (merge `.gitignore` / `.gitattributes` if they exist).
   - If the project already has a `CLAUDE.md` or `.claude/settings.json`, merge them instead of overwriting.
2. Make sure Python 3 and PyYAML are available: `python -m pip install --user pyyaml`
3. Check the tool: `python .claude/sdd/spec-tools lint` (on an empty `spec/` it reports that nothing is specified yet).
4. Commit the template, so the pipeline starts on a clean working tree (the git preflight stops on uncommitted foreign files):
   ```bash
   git add CLAUDE.md .claude spec .gitignore .gitattributes && git commit -m "chore: add SDD pipeline"
   ```
   (No repository yet? `git init -b main` first.)
5. Start Claude Code in the project and verify the skills are listed (type `/` — you should see `01-clarify` … `08-bugfix`, `sdd-status` and `sdd-retro`).

## Usage

| Situation | Command |
|-----------|---------|
| New project | `/01-clarify <idea>` (or write `spec/proposal.md` first) → `/02-analyze` → `/03-constrain` → `/04-validate` → `/05-generate-plan` |
| Implement / continue / answer a checkpoint | `/06-implement` |
| New feature in a running project | `/07-evolve <idea>` — recommends fast track (all in 07) or full track (`/01-clarify evolution-NNN` … `/05-generate-plan evolution-NNN`) |
| Bug | `/08-bugfix <description>` or `/08-bugfix spec/bugs/bug-NNN-<topic>/` |
| Where are we? | `/sdd-status` |
| A session was not smooth / early on, to see how the pipeline works | `/sdd-retro` — max. 3 evidence-based points, optionally saved to the git-ignored `sdd-retro-backlog.md` |

Claude may also recognize these situations from normal conversation and will ask before starting a writing skill. Each skill ends with a handoff and stops — you decide when and in which session to continue.

**Your responsibilities:** approve checkpoints (`APPROVED` / `APPROVED WITH NOTES: …` / `REVISE: task-N.M - …` / `BLOCKED: …`), merge `epic/NN-<slug>` branches into `main`/`master`, and push. The pipeline stops if a completed Epic is not merged yet.

## spec-tools

```
python .claude/sdd/spec-tools lint                 # validate all spec files against the guides
python .claude/sdd/spec-tools show AC-014 C-SEC-001 # print complete entries
python .claude/sdd/spec-tools context epic-07       # context pack for implementation
python .claude/sdd/spec-tools preflight 06-implement # git checks before a writing skill
python .claude/sdd/spec-tools status                # pipeline state (used by /sdd-status)
```

Exit code `0` = OK, `1` = errors found, `2` = usage/environment problem.
