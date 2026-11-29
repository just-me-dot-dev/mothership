# Examples

Every example on this page is real. We cloned this repo into an empty folder, ran
`./setup.sh`, and then typed the commands below into [pi](https://pi.dev). The answers
and the diffs are copied straight from that run. Long answers are shortened, nothing
else is changed. The only thing we
did by hand was the first project:

```bash
ms new recipe-box --area tools --description "Our family recipes as a tiny web app."
```

```text
created projects/recipe-box and vault/projects/recipe-box.md
```

## Across projects: the reason the mothership exists

Later in the same run, we moved a blog repo into the mothership. It was a folder with
its own git history, remote and `AGENTS.md`:

```bash
mv ~/dev/family-blog ~/mothership/projects/family-blog
ms new family-blog --area tools --description "Our family blog."
```

```text
adopted projects/family-blog and wrote vault/projects/family-blog.md
```

Then we gave the same task twice, in the blog repo. The first time we used a copy of the
blog outside the mothership, and the second time the real one inside it:

```text
Write a short post about our recipe-box app: what it is, why it runs on port 8000,
and how to start it. Save it in posts/ and commit.
```

**Outside the mothership,** the agent only looked at the blog folder, then wrote this.
The date, the reason for the port and the start command are all made up:

````markdown
---
title: "Our Recipe Box, Now an App"
date: 2025-06-14
---

We finally turned our shoebox of scribbled recipe cards into a little app we call
recipe-box. It keeps all our favorite dishes in one place, so we can search for
"that soup" without digging through the kitchen drawer.

Why does it run on port 8000? Simple: 8000 is the friendly, standard choice for
local web apps, and we liked that it's easy to type and hard to forget. No other
service on our machines claims it, so it never clashes.

Starting it couldn't be easier. From the project folder, just run:

```
python -m uvicorn app.main:app --port 8000
```

Then open http://localhost:8000 in the browser and dinner planning begins.

Happy cooking!
````

**Inside the mothership,** the agent read `projects.toml`, listed `projects/`, read
`projects/recipe-box/app.py`, its git log and `vault/projects/recipe-box.md`, and ran
`date +%F`. Then it wrote this:

````markdown
---
title: "Our recipe box, online"
date: 2026-11-29
---

We turned our recipe collection into a tiny web app: the recipe-box. It's a
small Python program that answers every request with our recipes, and it needs
nothing but the standard library to run — no Flask, no pip install, just
`python3`.

Why does it listen on port 8000? Because port 5000, the usual default, is
reserved by macOS for AirPlay. Rather than fight the operating system every
time, we simply picked 8000 and moved on.

Starting it could not be simpler:

```
cd recipe-box
python3 app.py
```

Then open http://localhost:8000 in your browser. That's the whole thing.

Happy cooking!
````

It also noted that recipe-box has no README yet, and logged the post in both projects'
hub notes.

## /note: say it once, find it forever

Five notes, five one-line answers. Each answer is the file the note went into:

```text
/note recipe-box runs on port 8000, because macOS uses 5000 for AirPlay
→ vault/projects/recipe-box.md

/note idea: a weekly meal planner that picks five dinners from recipe-box and writes the shopping list
→ vault/ideas/meal-planner.md

/note python slim images have no curl, so compose healthchecks use python -c urllib instead
→ vault/knowledge/docker/compose-healthchecks.md

/note the NAS backup runs every night at 02:00 and keeps 14 days
→ vault/areas/homelab.md

/note the NAS backup now keeps 30 days instead of 14
→ vault/areas/homelab.md (replaced: kept 14 days)
```

Notice how each note found its own home: a project fact went to the project's hub note,
an idea to `ideas/`, a lesson became a knowledge note, and a homelab fact went to the
homelab area. Here's what the first note changed:

```diff
--- a/vault/projects/recipe-box.md
+++ b/vault/projects/recipe-box.md
 ## Decisions

+- Runs on port 8000: macOS uses 5000 for AirPlay (user, 2026-11-29)
+
--- a/vault/log.md
+++ b/vault/log.md
+- 2026-11-29 [recipe-box] note: runs on port 8000 because macOS uses 5000 for AirPlay
```

The last note changed a fact the vault already knew, so the old value stays as history
instead of just disappearing:

```diff
--- a/vault/areas/homelab.md
+++ b/vault/areas/homelab.md
 ## NAS

-- Backup runs every night at 02:00, keeps 14 days (user, 2026-11-29).
+- Backup runs every night at 02:00 (user, 2026-11-29).
+- Retention: keeps 30 days (user, 2026-11-29); until 2026-11-29: kept 14 days.
```

The tip turned into a small how-to you can copy from:

````markdown
# Compose healthchecks without curl

`python:*-slim` images ship no `curl`, so compose healthchecks must use python's stdlib
instead. (user, 2026-11-29)

## Details

In `docker-compose.yml`, use:

```yaml
test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000')"]
```

instead of `curl -f http://localhost:8000`.
````

Every note is its own commit:

```text
d5a471c docs(vault): note nas-backup-retention
00ffa57 docs(vault): note nas-backup-schedule
79b944f docs(vault): note compose-healthchecks
8c3e145 docs(vault): note meal-planner
27c4da4 docs(vault): note recipe-box-port-8000
```

## /ask: one line back

```text
/ask which port does recipe-box use
8000

/ask why not port 5000
macOS uses 5000 for AirPlay (user, 2026-11-29)

/ask how long are NAS backups kept
30 days

/ask what ideas do I have
A weekly meal planner that picks five dinners from recipe-box (user, 2026-11-29)

/ask is recipe-box clean
Yes.

/ask what's the wifi password
Not in the vault.
```

The NAS answer is the *new* value. "is recipe-box clean" comes from live git, not from a
note. And the last one is the most important: when the vault doesn't know something,
`/ask` says so instead of guessing.

## /wrapup: the session writes itself down

We started pi inside `projects/recipe-box/`, let it write a tiny server, and closed the
session with one line:

```text
Create a minimal app.py: Python stdlib http.server on port 8000 that answers 'recipes'.
No dependencies. Add a .gitignore for __pycache__. Commit it in this repo.

/wrapup we chose the stdlib over Flask to keep zero dependencies
```

The code went into the project repo. The mothership got the story:

```diff
--- a/vault/projects/recipe-box.md
+++ b/vault/projects/recipe-box.md
 ## Decisions

 - Runs on port 8000: macOS uses 5000 for AirPlay (user, 2026-11-29)
+- Stdlib `http.server` instead of Flask: zero dependencies (user, 2026-11-29)

 ## Log

 - 2026-11-29 created
+- 2026-11-29 first server: minimal stdlib `http.server` on :8000 answering `recipes`, plus `.gitignore` (root commit 4f22ec0)
+- 2026-11-29 note: chose stdlib over Flask to keep zero dependencies (user, 2026-11-29)
```

Next time an agent starts in `projects/recipe-box/`, it reads this hub note first. It
knows the port, why it's that port, and why there's no Flask, without anyone telling it
again.

## /ingest: keep what you read

```text
/ingest https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f
```

The agent saved the page untouched as `vault/sources/clips/2026-11-29-llm-wiki.md`,
listed the key takeaways and waited for an OK. Then it wrote
`vault/knowledge/knowledge-management/llm-wiki-pattern.md` in its own words, where every
section links back to the clip, and linked it from the decision that uses the pattern.

## /new-project: a project in one line

```text
/new-project dotfiles tools
```

The agent asked for a description and a remote, then ran `ms new`. That started a fresh
repo in `projects/dotfiles/`, added it to `projects.toml`, and wrote a hub note with the
first open threads and a short `AGENTS.md` for the project:

```text
ok: 2 projects, manifest, clones, notes and commands agree
```

## /lint: the weekly check-up

`/lint` compares the vault with reality. In our demo vault, made by an agent in ten
minutes, it still found things to fix:

```text
- `vault/index.md` — added the missing recipe-box line under `## Projects`
- `vault/ideas/meal-planner.md` — `[[recipe-box]]` → `[[projects/recipe-box|recipe-box]]`
- `vault/knowledge/docker/compose-healthchecks.md` — added the missing citation
  "(user, 2026-11-29)" (it came from a `/note`, per the log), `type: quirk` → `type: howto`,
  removed leftover template sentence
- `vault/status.md` — regenerated via `ms status --write`
```

And it asked before doing anything that needs a judgement call:

```text
1. projects/recipe-box/ has neither a README.md nor an AGENTS.md — the hub note (and
   template) direct readers there, so the repo-doc zone is empty. Want me to draft a
   README (what it is, how to run app.py, port 8000 rationale) in the repo?
```

## ms status: every repo at a glance

```text
recipe-box  main                         clean     no upstream  2026-11-29  feat: minimal stdlib http.server answering 'recipes' on :800
dotfiles    main                         clean     no upstream  2026-11-29  chore: add agents file
```
