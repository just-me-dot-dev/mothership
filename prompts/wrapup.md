---
description: End of session - write back to the mothership vault
argument-hint: "[extra notes]"
---
Wrap up this session and write what matters back into the mothership (find it
with `ms root`). Follow its AGENTS.md, especially the ownership zones.

Extra notes from the user (may be empty): $ARGUMENTS

1. Get today's date with `date +%F`; use it for every dated line.
2. Work out which project(s) or areas this session touched. If unclear, ask.
3. For each project, update `vault/projects/<name>.md`:
   - Log: one dated line per meaningful outcome (what changed, not how).
   - Decisions: add decisions we made, with a one-line reason. For a big
     decision, also write `vault/decisions/NNNN-title.md` from
     `vault/_templates/decision.md` and link it.
   - Open threads: add what is left open, remove what we finished.
   - Status: if it changed, update it in the hub note and in `projects.toml`.
4. Lessons: did we learn something general that took effort (a fix, a quirk, a
   working config)? Write or update a note in `vault/knowledge/<topic>/`, citing
   the project and today's date. Skip it if it is project-specific; that belongs
   in the repo or the hub note.
5. Append one line per event to `vault/log.md`.
6. Do not copy facts that live in the project repo; link instead.
7. Run `ms status --write` (and `ms areas` if a status changed), then commit the
   mothership as `docs(vault): wrap up <project or topic>` and push if it has a
   remote.
8. Report in three bullets what you wrote.
