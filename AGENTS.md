# Mothership

The mothership is the user's control center. Every project lives below it, side by
side, so an agent working in one project can see all the others. Every agent session
starts here or in one of its projects. This file is
loaded in every session under this directory, including all project sessions. Keep it
short: it says where things are, not what they contain.

## 1. The idea

Three layers, after Andrej Karpathy's "LLM Wiki" pattern:

| Layer | Where | Role |
|---|---|---|
| Sources | `projects/*` (code), live git state, `vault/sources/` | The truth. Read it, never rewrite it. |
| Vault | `vault/` (plain Markdown) | What we know: hub notes, areas, knowledge, decisions, log. Kept current by the agent. |
| Schema | this file, `prompts/` | How the vault is built and which workflows keep it alive. |

The user works through agent sessions: they say things with `/note`, ask with `/ask`,
and the agent does all the writing, filing, linking, logging and committing.

## 2. Layout

| Path | Content |
|---|---|
| `projects.toml` | The list of every project. Edit it with `ms new`, or by hand. |
| `projects/<name>/` | A clone of a project repo. Gitignored: each one is its own repo. |
| `vault/` | The knowledge base in Markdown with `[[wikilinks]]`, see section 3. |
| `prompts/` | The slash commands. `setup.sh` links them into the agent. |
| `tools/ms/`, `bin/ms` | The `ms` command line tool. `ms root` prints this directory. |

## 3. Vault and ownership zones

| Zone | Paths | Rule for the agent |
|---|---|---|
| **the user's words** | `ideas/` | Ideas in the user's own wording, written from `/note`. Append and link, never rephrase. |
| **agent** | `index.md`, `log.md`, `projects/`, `areas/`, `knowledge/`, `decisions/` | The agent maintains it. |
| **sources** | `sources/` | Raw material: clips, files, notes. Immutable: never edit after capture, only add. |
| **generated** | `status.md`, the `## Projects` list at the end of each area note | Written by `ms status --write` and `ms areas`. Never edit by hand. |

Every note in the agent zone has frontmatter with `owner: agent`. Notes in
`_templates/` are templates, not knowledge.

- `index.md`: catalog of the vault. Every new agent-zone page gets a line here.
- `log.md`: append-only, newest at the bottom, one line per event:
  `- YYYY-MM-DD [project-or-area] what happened`.
- `projects/<name>.md`: one hub note per project. The repo (`README.md`, `AGENTS.md`)
  owns what the project *is*: setup, architecture, how to run it. The hub note owns
  what *happened* and what is *next*: decisions with their reasons, open threads, the
  log. If a fact describes the code, it belongs in the repo.
- `areas/<area>.md`: one note per area; hand-written sections first, the generated
  `## Projects` list last.
- `decisions/NNNN-title.md`: one decision per file. Context, decision, consequences.

### Knowledge

- `sources/`: the raw material. `sources/clips/YYYY-MM-DD-slug.md` for web pages and
  pasted text, `sources/files/` for PDFs and other files, `sources/notes/` for raw
  notes from the user. Frontmatter `owner: source`, `origin`, `captured`.
- `knowledge/<topic>/<slug>.md`: compiled notes, one topic each, written in our own
  words from the sources. Frontmatter: `owner: agent`, `type` (howto, reference,
  concept), `tags`, `sources` (wikilinks), `verified` (date the content was last known
  true). Template: `_templates/knowledge.md`.

Rules:

- Dates come from `date +%F`. Never guess today's date.
- Update an existing note before creating a new one. Search first (`rg`).
- Every fact links to its source. Facts from `/note` cite "(user, YYYY-MM-DD)" inline,
  session lessons cite the project and date; both count as a source and need no file
  in `sources/`.
- New information that contradicts a note: fix the note, keep the old state in one
  line ("until 2026-06: ..."), log it.
- Search is `rg`. No embeddings, no index: plain text is faster at this size and
  cannot drift away from the files.

## 4. Sources of truth

Each fact has exactly one home. Link to it, never copy it.

- How a project works: the project repo (`AGENTS.md`, `README.md`, docs).
- What a project's code looks like right now: `ms status`, git in the repo.
- Why something is the way it is: `vault/decisions/` and hub notes.
- General how-tos and lessons: `vault/knowledge/`, backed by `vault/sources/`.
- Secrets: the user's password manager. Notes say where a secret lives, never its
  value. Never write a password, token or key into the vault.

When the vault and a source disagree, the source wins. Fix the vault and log it.

## 5. Working in a project

- Sessions start in `projects/<name>/`. That repo's `AGENTS.md` applies on top of
  this file.
- Project work is committed in the project repo, as usual.
- From a project session, write to the mothership only in that project's hub note and
  in `log.md`, then commit the mothership.
- Before larger work, read the hub note: it has the decisions and open threads.

### Across projects

Projects depend on each other: a blog post about a tool, an app that calls an API,
a deploy repo for a service. The other project is always right next door.

- When a task touches another project, find it in `projects.toml`, then read its
  code, `README.md`, `AGENTS.md` and hub note in `projects/<name>/` and
  `vault/projects/<name>.md`. Read the real files; never work from memory or guesses.
- Facts about the other project come from its repo. If its docs and its code
  disagree, the code wins.
- Change another project only when the task asks for it. Each change is committed in
  the repo it belongs to, never mixed into the current one.
- If the other project is in the manifest but not cloned, say so and suggest
  `ms sync`.

## 6. Workflows

| Command | When |
|---|---|
| `/note <text>` | The user tells the mothership something. Filed at once, committed, one-line reply. |
| `/ask <question>` | The user asks the mothership. One-line answer from the vault and repos, never a guess. |
| `/wrapup` | End of every session with real changes. Updates hub note, log, status. |
| `/ingest <url\|path\|text>` | New knowledge from outside: captures the source, compiles knowledge notes. |
| `/new-project <name>` | A new project. Runs `ms new`, then writes the hub note with the user. |
| `/lint` | Health check of the vault against the sources. Weekly. |

`ms` commands: `ms list`, `ms status [--fetch] [--write]`, `ms sync`,
`ms new <name> --area <area> --description <text> [--remote <url>]`, `ms areas`,
`ms check`, `ms root`.

Areas in use: `tools`, `homelab`, `home`, `unsorted`. Add a new area only with an
area note in `vault/areas/`.

## 7. Boundaries

- Write only inside the mothership and its projects. Never change files outside it
  (`~/.local/bin`, agent config folders, dotfiles), and never run `./setup.sh`: the
  user runs it. Report such problems instead.

## 8. Git

- Vault changes are committed straight to `main` as `docs(vault): <subject>`. Commit
  after every workflow run, and push when there is a remote.
- Never commit anything below `projects/`.

## 9. Privacy

- The mothership is private. Its remote must be a private repository. Never push it
  anywhere public, and never copy vault content into public output unless the user
  asks for that specific content.
