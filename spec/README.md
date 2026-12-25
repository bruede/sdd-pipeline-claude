# spec/ — Specification Workspace

This folder is managed by the SDD pipeline (see `CLAUDE.md`). Files are created **lazily** by the skills — do not create empty placeholders.

| Path | Content | Written by |
|------|---------|------------|
| `proposal.md` | Project proposal (your words) | you or `01-clarify` |
| `requirements.md` | Requirements `REQ-NNN` | `01-clarify` (+ append: `01` evolution mode, `07`, `08`, fixes: `04`) |
| `deviations.md` | Deviations `DEV-NNN` | `01-clarify` (+ append: `03`, `07`, `08`, `01`/`03` evolution mode) |
| `extensions.md` | Deferred/rejected ideas `EXT-NNN` | `01-clarify` (+ `07`, `01` evolution mode) |
| `acceptance_criteria.md` | WHEN-THEN-SHALL criteria `AC-NNN` | `02-analyze` (+ append: `02` evolution mode, `07`, `08`) |
| `constraints.md` | Technical constraints `C-<AREA>-NNN`, build & test commands | `03-constrain` (+ `03` evolution mode, `07` fast track) |
| `status_review.md` | Specification audit, verdict PASS/FAIL | `04-validate` |
| `master_index.md` | All Epics (planning data; status is in `status/`) | `05-generate-plan` (+ `05` evolution mode, `07`, `08`) |
| `plans/epic-NN-<slug>.yaml` | Epic plans | `05`, `07`, `08` |
| `status/epic-NN-<slug>.md` | Epic progress | `05`, `07`, `08`; updated by `06` |
| `evolutions/evolution-NNN-<topic>/` | Feature requests (`proposal.md` with track + status chain, `review.md` delta audit, attachments) | you or `07-evolve`; full track: `01`–`05` in evolution mode |
| `bugs/bug-NNN-<topic>/` | Bug reports (`description.md` + logs) | you or `08-bugfix` |

Formats: `.claude/skills/*/` (spec-phase guides) and `.claude/sdd/` (shared guides).
Check consistency anytime: `python .claude/sdd/spec-tools lint`.

**Starting a new project:** either write `proposal.md` yourself (template: `.claude/sdd/intake-format.md` § 2) or just run `/01-clarify <your idea>`.
**Reporting a bug with logs:** create `bugs/bug-NNN-<topic>/` with `description.md` (template: `.claude/sdd/intake-format.md` § 3) and the log files, then run `/08-bugfix spec/bugs/bug-NNN-<topic>/`.
