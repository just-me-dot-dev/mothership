---
description: Add knowledge to the mothership from a URL, a file or pasted text
argument-hint: "<url | path | text>"
---
Ingest this into the mothership knowledge base (find it with `ms root`). Follow
its AGENTS.md, section "Knowledge".

Input: $ARGUMENTS

1. Capture the source, unchanged:
   - URL: fetch it as markdown and save it as `sources/clips/YYYY-MM-DD-slug.md`.
   - File: copy it to `sources/files/` (lower case, no spaces) and read it.
   - Pasted text: save it as `sources/clips/YYYY-MM-DD-slug.md` with origin
     `user`.
   Use the `_templates/source.md` frontmatter. Never edit a source after this
   step.
2. Tell the user the 3-5 key takeaways in a few bullets and which knowledge notes
   you will create or update. Wait for an OK or corrections.
3. Compile: search `knowledge/` first (`rg`) and update matching notes before
   creating new ones. New notes use `_templates/knowledge.md` in
   `knowledge/<topic>/<slug>.md`. Every fact links to the source. If the source
   contradicts an existing note, say so and fix the note.
4. Link the new knowledge from related area or hub notes where it helps, add new
   notes to `index.md`, append a line to `log.md`.
5. Commit the mothership as `docs(vault): ingest <slug>` and push if it has a
   remote.
