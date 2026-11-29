---
description: Tell the mothership something; it is filed and committed at once
argument-hint: "<text>"
---
File this note from the user into the mothership vault right away. Find the
mothership with `ms root`, and follow its AGENTS.md.

Note: $ARGUMENTS

1. Decide where it belongs. Search the vault first (`rg`) for a page that
   already covers it:
   - about one project: its hub note in `projects/` (Log, Decisions or Open
     threads)
   - a general how-to, quirk or lesson: a note in `knowledge/<topic>/`
     (update an existing one before creating a new one)
   - an idea that is not a project yet: `ideas/<slug>.md`, in the user's own
     words (new note, or append to the matching idea)
   - a decision with a reason: the hub or area note, or `decisions/` if it is big
   - a to-do: the Open threads of the matching hub or area note
   - anything else area-wide: the area note
   If it sounds like a new project, do not create it: answer with a one-line
   suggestion to run `/new-project`. Ask one short question only if two
   destinations are equally likely.
2. Write it. Keep it short and factual; mark where it came from as
   "(user, YYYY-MM-DD)", with today's date from `date +%F`, never a guess. If it contradicts what the vault says, replace the old
   value, keep it in one line ("until YYYY-MM-DD: ..."), and mention it in your
   reply. New pages get a line in `index.md`.
3. Append a line to `log.md`, commit the mothership as `docs(vault): note <slug>`
   and push if it has a remote.
4. Reply with exactly one line: `→ <path>`, plus `(replaced: <old value>)` if
   something changed. Nothing else.
