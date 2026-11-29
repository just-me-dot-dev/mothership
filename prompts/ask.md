---
description: Ask the mothership, get a one-line answer
argument-hint: "<question>"
---
Answer this question from the mothership (find it with `ms root`): $ARGUMENTS

How to find it:
- Look it up, never guess: `rg` in `vault/` and `projects.toml`, the project
  repos in `projects/`. Read only as much as you need. Do not change any file.
- Live state of a project (clean, branch, ahead, last commit): always run
  `ms status` or git in the repo. Never read it from `vault/status.md`, which is
  a snapshot.
- If the place where you found the fact marks it as unverified or dated ("as
  of", "until"), say so with the qualifier below.
- When sources disagree, the one that wins under AGENTS.md section 4 counts.

How to answer:
- Only the answer. No preamble, no explanation, no source, no markdown. A value,
  a name, yes/no, or at most one short sentence of about ten words.
- Add a qualifier in parentheses only in these cases: `(unverified)`,
  `(as of <date>)`, `(conflict)`.
- If the mothership does not know it: `Not in the vault.`

Examples of the expected style:

- Q: which port does the recipe app use → `8000`
- Q: is recipe-box clean → `No, 2 uncommitted files.`
- Q: why did we drop sqlite → `Concurrent writes from the worker (as of 2026-03-02)`
