# mothership

**Your projects can't see each other. The mothership puts them side by side, so your
coding agent can.**

Your projects depend on each other all the time: a frontend and its backend, a deploy
repo and the services it runs, a library and the apps that use it, docs and the tool
they explain. But an agent only knows the repo it starts in. Ask it for something that
needs the project next door, and it either asks you for things it could look up, or it
makes them up.

The mothership is one repo that holds all your projects in `projects/`, plus one
`AGENTS.md` at the top that every session loads. Start your agent in any project and
it knows every other project: where it is, what it does, and what you decided about
it.

## See the difference

We gave the same task to the same agent twice, in a deploy repo: *"Add our recipe-box
app as a service to docker-compose.yml and commit."*

**The deploy repo on its own.** The agent searched the disk, found nothing, and stopped:

```text
I couldn't find the recipe-box app anywhere on this machine [...]
1. Where is the recipe-box repo?
2. What port does it listen on?
3. Healthcheck: is there an HTTP endpoint like /health I can hit with curl/wget?
4. Any environment variables, volumes, or dependencies?
```

**The same deploy repo inside the mothership.** The agent read `projects.toml`, the
app's notes, its `Dockerfile` and `app.py`, and wrote the service:

```yaml
services:
  recipe-box:
    build:
      context: ../recipe-box
    ports:
      - "8000:8000"
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:8000/"]
```

Asking is the good case. In a second test, a docs repo had to explain the same app. On
its own, the agent didn't ask: it claimed port 8000 is "the friendly, standard choice"
and that the app starts with `python -m uvicorn app.main:app`. Both made up. Inside the
mothership it wrote the real reason (macOS takes port 5000 for AirPlay) and the real
command (`python3 app.py`).

All outputs are real and only shortened. [`examples/`](examples/README.md) has the full
runs.

## What you get

| You want to ... | You do | What happens |
|---|---|---|
| start a new project | `/new-project recipe-box` | the agent asks a few questions, creates the repo (on GitHub if you like), clones it, registers it, writes its notes |
| bring in a repo you have | `/new-project dotfiles` and give the URL | it's cloned into `projects/dotfiles/` and registered |
| bring in a folder you have | move it to `projects/`, then `/new-project` | adopted as it is, with its git history and remote |
| work across projects | start in one, mention the other | the agent reads the other repo next door |
| close a work session | `/wrapup` | what happened, what you decided and what's open goes into the project's notes |
| see every repo at once | `ms status` | branch, changes, ahead/behind and last commit of every project |
| set up a new machine | clone the mothership, `./setup.sh`, `ms sync` | every project with a remote is back where it was |

And as a bonus, a second brain that writes itself:

| You want to ... | You type | You get |
|---|---|---|
| remember something | `/note the NAS backup runs every night at 02:00 and keeps 14 days` | `→ vault/areas/homelab.md` |
| change a fact | `/note the NAS backup now keeps 30 days instead of 14` | `→ vault/areas/homelab.md (replaced: kept 14 days)` |
| know something | `/ask how long are NAS backups kept` | `30 days` |
| keep an article | `/ingest <url>` | the page saved untouched, plus a note in the agent's words |
| check that nothing drifted | `/lint` | a list of problems, the mechanical ones already fixed |

Every one of these ends in a git commit, so nothing is ever lost and anything can be
undone.

## Quick start

You need `git`, [uv](https://docs.astral.sh/uv/) and pi or Claude Code. To let the
agent create GitHub repos for new projects, also install `gh` and run `gh auth login`;
without it, the agent asks you to create the repo yourself.

**1. Get your own copy, and keep it private.** Your mothership will soon know all your
projects and plans. Click **Use this template** on GitHub and pick **Private**, or
create an empty private repo first, then clone the blueprint and point it there:

```bash
git clone https://github.com/just-me-dot-dev/mothership ~/mothership
cd ~/mothership
git remote set-url origin git@github.com:<you>/mothership.git   # a PRIVATE repo
```

**2. Run the setup.** It puts `ms` on your PATH and links the slash commands into pi
(`~/.pi/agent/prompts/`) and Claude Code (`~/.claude/commands/`). It never overwrites
anything you already have.

```bash
./setup.sh
```

```text
linked ~/.local/bin/ms
linked ~/.pi/agent/prompts/note.md
...
ok: 0 projects, manifest, clones, notes, areas and commands agree
```

If the setup says `~/.local/bin` is not on your PATH, add the line it prints, open a
new terminal, and only then start your agent: it needs `ms` on its PATH.

**3. Bring in your first two projects.** Pick two that belong together, like a frontend
and its backend, or a service and its deploy config. Start your agent in
`~/mothership` and type:

```text
/new-project my-api
```

Project names are lower case, with hyphens instead of spaces.

The agent asks where the code lives, sets it up in `projects/`, and registers it. Do
the same for the second one.

**4. Work across them.** Start your agent inside one project and ask for something that
needs the other:

```bash
cd ~/mothership/projects/my-frontend
```

```text
Add a page that lists the users from my-api. Use its real routes.
```

The agent reads `projects/my-api/` next door. When you're done, type `/wrapup`.

## Projects in the mothership

Every project is its own git repo in `projects/<name>/`, with its own remote, history
and deploys. The mothership doesn't touch that; it's not a monorepo and there are no
submodules. It only keeps three things per project: a line in `projects.toml`, the
clone in `projects/`, and a hub note in `vault/projects/<name>.md`.

Who creates what:

| Situation | Who does what |
|---|---|
| Brand-new project, on GitHub | `/new-project`: the agent runs `gh repo create <name> --private` (or asks you for an empty repo), clones it, registers it |
| Brand-new project, local only | `/new-project`: `ms new` runs `git init` in `projects/<name>/`; add a remote any time later |
| Repo that exists on a server | `/new-project` with the URL: `ms new --remote <url>` clones it |
| Folder somewhere on your disk | you move it (or say yes when the agent asks to), `ms new` adopts it with its remote |
| New machine | you clone the mothership, `ms sync` clones every project from `projects.toml` that has a remote; local-only projects exist only on the machine where you made them |

`projects/` is gitignored. The mothership's own history only has the manifest and the
notes, never your code.

## Working across projects

Agents load `AGENTS.md` from the directory they start in and from every parent
directory. That's the whole trick. A session in `projects/my-frontend/` loads the frontend's
`AGENTS.md` *and* the mothership's `AGENTS.md` above it, and the mothership's one says:

- Every project is listed in `projects.toml` and cloned in `projects/<name>/`.
- When a task touches another project, read its real code, `README.md`, `AGENTS.md` and
  hub note. Never work from memory.
- If the other project's docs and code disagree, the code wins.
- Change another project only when the task asks for it, and commit each change in the
  repo it belongs to.

Typical cases:

- docs writing about a tool, with the tool's real code and flags
- a frontend calling a backend, with the backend's real routes
- a deploy repo for a service, with the service's real ports and env vars
- a shared library and the apps that use it: "which of my projects still use v1?"

## Bonus: a second brain

The same vault that holds the project notes also holds everything else you know. You
never edit it by hand. You talk, and the agent files, links, logs and commits:

```text
/note recipe-box runs on port 8000, because macOS uses 5000 for AirPlay
→ vault/projects/recipe-box.md

/ask why not port 5000
macOS uses 5000 for AirPlay (user, 2026-11-29)

/ask what's the wifi password
Not in the vault.
```

The pattern is Andrej Karpathy's
[LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f): sources
stay untouched, the agent compiles what you know into plain Markdown, and `AGENTS.md`
is the schema. Search is `rg`. There's no vector index that could go stale.

## How it works

```text
mothership/
├── AGENTS.md        the schema: projects, notes, who may write where
├── CLAUDE.md        points Claude Code to AGENTS.md
├── projects.toml    the list of every project
├── projects/        one clone per project, each its own repo (gitignored)
├── vault/           plain Markdown with [[wikilinks]]
│   ├── projects/    one hub note per project: decisions, open threads, log
│   ├── areas/       tools, homelab, home, ... with their projects
│   ├── knowledge/   how-tos and lessons, one topic per note
│   ├── decisions/   one file per big decision
│   ├── ideas/       your ideas, in your own words
│   ├── sources/     raw material: clips, files, notes (never edited)
│   ├── index.md     the catalog
│   └── log.md       one line per event, append-only
├── prompts/         the slash commands
└── tools/ms/        the ms command line tool
```

## The rules that keep it true

- **The source wins.** When a note and the repo disagree, the note is wrong. The agent
  fixes it and keeps the old value in one line.
- **One home per fact.** How a project works lives in its repo, what happened lives in
  the hub note. The agent links, it never copies.
- **Live state is computed.** `ms status` reads git every time; nobody writes "clean"
  into a note.
- **Boundaries.** The agent writes only inside the mothership and its projects, and
  never runs `setup.sh`.
- **No secrets.** A note says *where* a password lives, never the password.
- **`/ask` never guesses.** If it's not in the vault, the answer is `Not in the vault.`

## `ms`

```text
ms list [--area A] [--status S]   every project in projects.toml
ms status [--fetch] [--write]     live git state of every clone (--write: vault/status.md)
ms sync                           clone what is missing (new machine? this is it)
ms new NAME --area A --description D [--remote URL]
                                  adopt projects/NAME, clone URL, or start a new repo
ms areas                          refresh the project lists in the area notes
ms check                          manifest, clones, hub notes, areas and commands agree?
ms root                           where the mothership is (the prompts use this)
```

It's about 800 lines of Python with no dependencies. `uv run --project tools/ms pytest`
runs the tests.

## FAQ

**Which agents does it work with?** pi and Claude Code get the slash commands from
`./setup.sh`. Any agent that reads `AGENTS.md` (Codex, Cursor, ...) follows the rules;
paste a prompt from `prompts/` to run a workflow.

**Do my projects have to move?** Yes, into `projects/`, because that's what puts them
under the mothership's `AGENTS.md`. Their remotes, branches and history stay exactly as
they are.

**Is my data safe?** It's as private as the repo you push it to. Keep the mothership
private, and keep secrets in your password manager.

**How do I keep it healthy?** Run `/wrapup` at the end of every session that changed
something, and `/lint` once a week.

## Limits

- The agent writes the notes, so it can also get things wrong. Every change is a commit:
  read the diffs now and then, and `git revert` what you don't like.
- Reading the project next door costs time and tokens. The agent reads what the task
  needs, not everything.
- It's built for one person with many projects, not for a team editing at once.

## Story

We built this for ourselves and wrote about it:
[just-me.dev/blog/mothership](https://just-me.dev/blog/mothership).

## License

MIT
