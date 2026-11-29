---
description: Add a project to the mothership (clone or new repo, manifest, hub note)
argument-hint: "<name> [area]"
---
Add the project from these arguments to the mothership (find it with `ms root`):
$ARGUMENTS. The first word is the project name, an optional second word the
area. Follow the mothership AGENTS.md.

1. Ask the user in one message for what you do not know yet: a one-line
   description, the area (one from AGENTS.md), a git URL if the project already
   exists somewhere, and what the project should do in a few sentences. Wait for
   the answer.
2. Run `ms new <name> --area <area> --description "<description>"`, plus
   `--remote <url>` for an existing repo. It clones the repo or starts a new one
   in `projects/<name>/`, adds it to `projects.toml` and writes
   `vault/projects/<name>.md`.
3. If the project has no `AGENTS.md` yet: write a short one in
   `projects/<name>/` with only what is specific to this project (purpose,
   stack, how to run it). The mothership rules already apply; do not copy them.
   Commit it in the project repo as `chore: add agents file`.
4. Fill the hub note: purpose, links, first open threads. Run `ms areas`, add
   the project to the Projects list in `vault/index.md` and append a line to
   `vault/log.md`.
5. Run `ms check`, then commit the mothership as `docs(vault): add project
   <name>` and push if it has a remote.
6. Tell the user how to start working: `cd "$(ms root)/projects/<name>"` and
   start the agent there.
