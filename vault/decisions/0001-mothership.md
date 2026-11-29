---
owner: agent
date: 2026-11-29
status: accepted
---
# 0001 One mothership for everything

## Context

Projects, notes and docs were scattered over many folders and tools. The agent
started every session without memory, and docs went stale because nobody kept
them up to date.

## Decision

- One private repo, the mothership, is the root of all work. Sessions start
  there or in `projects/<name>/`, so its `AGENTS.md` is always loaded.
- Project repos are independent clones in `projects/`, listed in
  `projects.toml`. No submodules, no monorepo.
- Knowledge follows the LLM Wiki pattern: sources stay untouched, the vault is
  compiled and maintained by the agent, `AGENTS.md` is the schema.
- The user never edits the vault directly: `/note` and `/ask` are the way in
  and out.
- Live state is computed (`ms status`), never written by hand.

## Consequences

- Freshness depends on `/wrapup` at the end of sessions and a weekly `/lint`.
- `AGENTS.md` costs tokens in every session; keep it short.
