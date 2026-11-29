---
description: Add a project to the mothership (clone or new repo, manifest, hub note)
argument-hint: "<name> [area]"
---
Add the project from these arguments to the mothership (find it with `ms root`):
$ARGUMENTS. The first word is the project name (lower case, no spaces), an
optional second word the area. If the second word is not an area from AGENTS.md,
it is probably part of the name: ask, and suggest the name with hyphens
(`my-api`). Follow the mothership AGENTS.md.

1. Ask the user in one message for what you do not know yet: a one-line
   description, the area (one from AGENTS.md), what the project should do in a
   few sentences, and where the code lives:
   - it already has a git remote: the URL
   - it is a folder somewhere on this machine: the path
   - it is new: should it get a GitHub repo (private by default), or stay local
   Wait for the answer.
2. Set up the code:
   - existing remote: nothing to do, `ms new --remote <url>` clones it.
   - local folder: move it to `projects/<name>/` (`mv`, after the user said
     yes); `ms new` then adopts it as it is, with its remote.
   - new with a GitHub repo: if `gh auth status` works, run
     `gh repo create <name> --private`, take its SSH URL and use it as
     `--remote`. Without `gh`, ask the user to create an empty repo and send
     the URL.
   - new and local: nothing to do, `ms new` starts an empty repo.
3. Run `ms new <name> --area <area> --description "<description>"` (plus
   `--remote <url>` where it applies). It clones, adopts or starts the repo in
   `projects/<name>/`, adds it to `projects.toml` and writes
   `vault/projects/<name>.md`.
4. If the project has no `AGENTS.md` yet: write a short one in
   `projects/<name>/` with only what is specific to this project (purpose,
   stack, how to run it). The mothership rules already apply; do not copy them.
   Commit it in the project repo as `chore: add agents file`.
5. Fill the hub note: purpose, links, first open threads. Run `ms areas`, add
   the project to the Projects list in `vault/index.md` and append a line to
   `vault/log.md`.
6. Run `ms check`, then commit the mothership as `docs(vault): add project
   <name>` and push if it has a remote.
7. Tell the user how to start working: `cd "$(ms root)/projects/<name>"` and
   start the agent there.
