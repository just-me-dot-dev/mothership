---
description: Health check of the mothership vault against its sources
---
Lint the mothership (find it with `ms root`). Follow its AGENTS.md. The sources
win over the vault.

1. Run `ms check`, `ms areas` and `ms status --fetch --write`. List every problem.
2. Compare each hub note in `vault/projects/` with its source:
   - status and description against `projects.toml` and recent git activity
     (no commits for 60+ days but status "active" is suspicious),
   - facts against the project's `README.md` / `AGENTS.md`.
3. Check the vault itself: pages missing from `index.md`, broken wikilinks,
   orphan pages, contradictions between pages, open threads older than 30 days,
   projects in `unsorted`.
4. Check the knowledge: facts without a source (a
   `sources` link, or an inline "(user, date)" or project citation), sources not compiled into any
   note, `verified` older than 12 months, two notes on the same topic (merge
   them), edits inside `sources/` (`git log -- vault/sources` must only add
   files).
5. Never fix anything outside the mothership (links in `~/.local/bin`, agent
   config folders) and never run `./setup.sh`. Report those for the user.
6. Report the findings as a table (page, problem, proposed fix). Fix the
   mechanical ones (links, index, generated status) right away. Ask the user
   about everything that needs a judgement call.
7. Append a summary line to `vault/log.md`, commit as `docs(vault): lint` and
   push if it has a remote.
