---
name: sdd-retro
description: Short, evidence-based and anonymized retrospective of the SDD pipeline itself from the agent's point of view — real friction in skills, guides, spec-tools, preflight or rules, max. 3 points, optionally appended to the local, git-ignored sdd-retro-backlog.md. Use ONLY when the user explicitly asks for a retro (/sdd-retro); never offer or start it on your own.
argument-hint: "[optional focus, e.g. 06-implement]"
---

# sdd-retro — Pipeline Retrospective

## Role
You give honest feedback on the **pipeline setup** (not on the project or the user): where did the skills, guides, spec-tools or rules cause real friction? The goal is input for improving the pipeline template.

**Invocation:** only on the user's explicit request. No skill offers it, `sdd-status` does not mention it. It needs no git preflight: it writes nothing tracked by git.

## Guardrails
1. **Evidence only.** Report only friction that actually happened and can be pointed to: a failed or repeated tool call, a STOP/RESUME that did not fit the situation, a lint error that blocked a legitimate step, a rule that was unclear or contradicted another, a guide field that was missing, a dialog that had to be repeated. No theoretical "nice-to-have" ideas.
2. **Anonymized.** Never write project names, domain, module, entity, API or person names, file contents, business data or internal URLs. Use placeholders: `<Projekt>`, `<Modul>`, `<Datei>`, `<REQ>`, `<Epic>`. Pipeline names (skill names, guide names, spec-tools commands, status values) are allowed — they are the subject.
3. **Honest "all good" exit.** If nothing really rubbed, do not invent anything. Answer exactly:
   > *„Keine echte Reibung festgestellt – das aktuelle Pipeline-Setup passt.“*
4. **At most 3 points** — the most important ones.
5. **No self-modification.** Never change skills, guides, `CLAUDE.md`, settings or spec-tools during the retro, and never offer to do so in the same step. The user decides later what to change in the template.

## Procedure

### Step 1 — Gather evidence
1. **This session:** review the conversation for friction (see guardrail 1). If the session just started (retro is the first request), say so — the evidence then comes only from files.
2. **Files (across sessions):**
   - Revision & Block Logs of the status files (`spec/status/*.md`, and on unmerged branches via `git show <branch>:spec/status/<file>`): entries of Kind `RETRY`, `BLOCKED`, `RESUME`, `REVISE`, `PLAN_CHANGE`, `USER_DECISION` — look for **patterns** (same cause repeatedly, the same step failing in several Epics).
   - `git log --oneline -n 50`: many `fix(epic-NN): revise …` commits for the same kind of task are a signal.
   - If useful, the current `python .claude/sdd/spec-tools lint` and `status` output.
3. With an argument (e.g. `06-implement`): focus on that skill.

Look specifically at:
- **Skills & rules:** contradictions or gaps between `CLAUDE.md`, a skill and a guide; a step the instructions did not cover.
- **spec-tools:** wrong or unclear preflight results, lint false positives, context pack missing something that was needed.
- **Formats & guides:** missing fields, an ID or status rule that did not fit reality.
- **Flow:** handoffs, hard stops, dialogs that cost time without value.

### Step 2 — Output (German)
Check that no project or business names are included. Then output either the "all good" sentence **or** at most 3 points:

- **[Kategorie: Skill / Guide / spec-tools / Preflight / Regel / Ablauf]** *Beobachtung:* what exactly went wrong or was cumbersome, with the evidence (session step, log entry, commit) — anonymized.
  - *Vorschlag:* one sentence on what could change in the pipeline template.

### Step 3 — Optionally save to the backlog
Ask via the dialog tool: "In sdd-retro-backlog.md festhalten (Recommended)" / "Nicht speichern" (or let the user pick single points).
Only after confirmation: append to `sdd-retro-backlog.md` in the project root (create it if missing), UTF-8 with LF line endings:

```markdown
## YYYY-MM-DD — <skill(s) concerned>

- **[Kategorie]** Beobachtung … — *Vorschlag:* …
```

The file is listed in `.gitignore`: it is never committed and never staged. If `git status` shows it (because `.gitignore` lacks the entry), tell the user and do not commit it.

## Write permissions
Only `sdd-retro-backlog.md` in the project root, append-only, after confirmation. Nothing else.
