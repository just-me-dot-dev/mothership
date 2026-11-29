# mothership

**Your coding agent forgets everything after every session. The mothership gives it a
memory, and the agent keeps that memory up to date itself.**

You never write a note again. You say it in one line, and the agent files it in the
right place, links it, logs it and commits it. Later you ask, and you get a one-line
answer:

```text
you   /note recipe-box runs on port 8000, because macOS uses 5000 for AirPlay
agent → vault/projects/recipe-box.md

you   /ask which port does recipe-box use
agent 8000

you   /ask why not port 5000
agent macOS uses 5000 for AirPlay (user, 2026-11-29)

you   /ask what's the wifi password
agent Not in the vault.
```

That's real output from a fresh clone of this repo. It's plain Markdown and git.
There's no database and no vector index. It works with [pi](https://pi.dev) and
[Claude Code](https://claude.com/claude-code), and with any agent that reads
`AGENTS.md`.

Setup takes about five minutes.

## What you get

| You want to ... | You type | You get |
|---|---|---|
| remember something | `/note the NAS backup runs every night at 02:00 and keeps 14 days` | `→ vault/areas/homelab.md` |
| change a fact | `/note the NAS backup now keeps 30 days instead of 14` | `→ vault/areas/homelab.md (replaced: kept 14 days)` |
| keep an idea | `/note idea: a weekly meal planner that picks five dinners from recipe-box` | `→ vault/ideas/meal-planner.md` |
| save a lesson | `/note python slim images have no curl, so compose healthchecks use python -c urllib instead` | `→ vault/knowledge/docker/compose-healthchecks.md` |
| know something | `/ask how long are NAS backups kept` | `30 days` |
| see a project's state | `/ask is recipe-box clean` | `Yes.` |
| close a work session | `/wrapup we chose the stdlib over Flask` | hub note, decision, log and status updated, committed |
| keep an article | `/ingest https://example.com/article` | the page saved untouched, plus a knowledge note in your words |
| start a project | `/new-project recipe-box tools` | repo, manifest entry, hub note, `AGENTS.md` |
| check that nothing drifted | `/lint` | a table of problems, mechanical ones already fixed |
| see every repo at once | `ms status` | branch, changes, ahead/behind, last commit of every project |

Every one of these is a commit, so nothing is ever lost and you can undo anything with
git.

## Quick start

You need `git`, [uv](https://docs.astral.sh/uv/) and pi or Claude Code.

**1. Get your own copy, and keep it private.** Your mothership will soon know your
servers, projects and plans. Click **Use this template** on GitHub and pick
**Private**, or clone it and point it at a private repo of your own:

```bash
git clone https://github.com/just-me-dot-dev/mothership ~/mothership
cd ~/mothership
git remote set-url origin git@github.com:<you>/mothership.git   # a PRIVATE repo
```

**2. Run the setup.** It puts `ms` on your PATH and links the slash commands into pi
(`~/.pi/agent/prompts/`) and Claude Code (`~/.claude/commands/`). It never overwrites a
command you already have.

```bash
./setup.sh
```

```text
linked ~/.local/bin/ms
linked ~/.pi/agent/prompts/note.md
...
ok: 0 projects, manifest, clones, notes and commands agree
```

**3. Tell it something.** Start your agent in the mothership and type:

```text
/note I keep my dotfiles in ~/dotfiles and back them up to the NAS
```

You get one line back: the file it went into. Run `git log` and you'll find the commit.

**4. Bring in your projects.** Existing repos get cloned into `projects/`, new ones
start there:

```bash
ms new dotfiles --area tools --description "My shell and editor config." \
	--remote git@github.com:<you>/dotfiles.git
ms new recipe-box --area tools --description "Our family recipes as a tiny web app."
```

Or just type `/new-project recipe-box` and let the agent ask you the rest.

**5. Work the way you always do, plus one command.** Start your agent inside a project
(`cd ~/mothership/projects/recipe-box`) and work as usual. At the end, type `/wrapup`.
The agent writes down what happened, what you decided and what's still open. Tomorrow
it reads that back before it starts.

## Examples

[`examples/`](examples/README.md) has full sessions from a fresh clone: every command,
the agent's real answer and the git diff it made. Here's one: a `/wrapup` after a short
coding session in `projects/recipe-box`:

```diff
 ## Decisions

 - Runs on port 8000: macOS uses 5000 for AirPlay (user, 2026-11-29)
+- Stdlib `http.server` instead of Flask: zero dependencies (user, 2026-11-29)

 ## Log

 - 2026-11-29 created
+- 2026-11-29 first server: minimal stdlib `http.server` on :8000 answering `recipes`, plus `.gitignore` (root commit 4f22ec0)
+- 2026-11-29 note: chose stdlib over Flask to keep zero dependencies (user, 2026-11-29)
```

## How it works

```text
mothership/
├── AGENTS.md        the schema: where things live, who may write where
├── CLAUDE.md        points Claude Code to AGENTS.md
├── projects.toml    the list of every project
├── projects/        one clone per project, each its own repo (gitignored)
├── vault/           the wiki: plain Markdown with [[wikilinks]]
│   ├── index.md     the catalog
│   ├── log.md       one line per event, append-only
│   ├── projects/    one hub note per project: decisions, open threads, log
│   ├── areas/       tools, homelab, home, ... with their projects
│   ├── knowledge/   how-tos and lessons, one topic per note
│   ├── decisions/   one file per big decision
│   ├── ideas/       your ideas, in your own words
│   └── sources/     raw material: clips, files, notes (never edited)
├── prompts/         the slash commands
└── tools/ms/        the ms command line tool
```

The pattern is Andrej Karpathy's
[LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f), in
three layers:

1. **Sources** are the truth: your project repos, live git state, and the articles and
   files in `vault/sources/`. The agent reads them and never rewrites them.
2. **The vault** is what you know, compiled from the sources and kept current by the
   agent.
3. **The schema** is `AGENTS.md` plus the prompts: how the vault is built and which
   workflows keep it alive.

Agents load `AGENTS.md` from every parent directory. So when you start a session in
`projects/recipe-box/`, the agent reads the project's own rules *and* the mothership's
rules, and knows where to write things down.

## The rules that keep it true

A wiki an agent writes is only worth something if it can't quietly turn into fiction.
`AGENTS.md` makes sure of that:

- **The source wins.** When a note and the repo disagree, the note is wrong. The agent
  fixes it and keeps the old value in one line: `Until 2026-11-29: kept 14 days.`
- **One home per fact.** How a project works lives in its repo, what happened lives in
  the hub note. The agent links, it never copies.
- **Ownership zones.** Your ideas are never reworded, sources are never edited, and
  generated pages are never edited by hand.
- **Live state is computed.** `ms status` reads git every time; nobody writes "clean"
  into a note.
- **No secrets.** A note says *where* a password lives, never the password.
- **`/ask` never guesses.** If it's not in the vault, the answer is `Not in the vault.`

## `ms`

```text
ms list [--area A] [--status S]   every project in projects.toml
ms status [--fetch] [--write]     live git state of every clone (--write: vault/status.md)
ms sync                           clone what is missing (new machine? this is it)
ms new NAME --area A --description D [--remote URL]
ms areas                          refresh the project lists in the area notes
ms check                          manifest, clones, hub notes and commands agree?
ms root                           where the mothership is (the prompts use this)
```

It's about 800 lines of Python with no dependencies. `uv run --project tools/ms pytest`
runs the tests.

## FAQ

**Which agents does it work with?** pi and Claude Code get the slash commands from
`./setup.sh`. Any agent that reads `AGENTS.md` (Codex, Cursor, ...) follows the rules;
paste a prompt from `prompts/` to run a workflow.

**Why not Obsidian, Notion or a RAG server?** Because the agent is the editor. Plain
Markdown in git is something every agent can read, write, search with `rg` and commit,
and every change can be reviewed and undone. A vector index is one more thing that goes
stale.

**Is my data safe?** It's as private as the repo you push it to. Keep it private, and
keep secrets in your password manager. The vault only says where they are.

**What about a new machine?** Clone your mothership, run `./setup.sh` and `ms sync`,
and every project is back where it was.

**How do I keep it healthy?** Run `/wrapup` at the end of every session that changed
something, and `/lint` once a week.

## Limits

- The agent writes the vault, so it can also get things wrong. Every change is a commit:
  read the diffs now and then, and `git revert` what you don't like.
- The model can misread a note or file it in an odd place. The one-line reply tells you
  where it went, so you notice right away.
- It's built for one person with many projects, not for a team editing at once.

## Story

We built this for ourselves and wrote about it:
[just-me.dev/blog/mothership](https://just-me.dev/blog/mothership).

## License

MIT
