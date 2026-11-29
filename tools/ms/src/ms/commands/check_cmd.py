#!/usr/bin/env -S uv run

from pathlib import Path

from ms.gitstate import is_repo, remote_url
from ms.manifest import Project, load_manifest
from ms.paths import hub_note_path, manifest_path, projects_dir, vault_dir

COMMAND_DIRS: tuple[str, ...] = ("~/.pi/agent/prompts", "~/.claude/commands")


def check_clones(root: Path, projects: list[Project]) -> list[str]:
	"""
	This function checks that every local project is cloned with the remote
	from the manifest, and that projects/ holds nothing unknown.
	"""
	problems: list[str] = []
	base: Path = projects_dir(root)

	# Manifest against disk
	for project in (p for p in projects if p.local):
		repo: Path = project.directory(base)
		if not is_repo(repo):
			problems.append(f"{project.name}: not cloned (ms sync)")
			continue
		actual: str | None = remote_url(repo)
		if project.remote and actual != project.remote:
			problems.append(
				f"{project.name}: remote is {actual}, manifest says {project.remote}"
			)

	# Disk against manifest
	known: set[str] = {p.name for p in projects}
	if base.is_dir():
		for entry in sorted(base.iterdir()):
			if entry.is_dir() and entry.name not in known:
				problems.append(f"projects/{entry.name}: not in the manifest")
	return problems


def check_notes(root: Path, projects: list[Project]) -> list[str]:
	"""
	This function checks that every local project has a hub note and every hub
	note belongs to a project.
	"""
	problems: list[str] = []

	# Every local project has a note
	for project in (p for p in projects if p.local):
		if not hub_note_path(root, project.name).exists():
			problems.append(
				f"{project.name}: hub note vault/projects/{project.name}.md missing"
			)

	# Every note has a project
	known: set[str] = {p.name for p in projects}
	for note in sorted((vault_dir(root) / "projects").glob("*.md")):
		if note.stem not in known:
			problems.append(f"vault/projects/{note.name}: no project of that name")
	return problems


def check_areas(root: Path, projects: list[Project]) -> list[str]:
	"""
	This function checks that the area of every project has an area note.
	"""
	notes: set[str] = {n.stem for n in (vault_dir(root) / "areas").glob("*.md")}
	missing: set[str] = {p.area for p in projects} - notes
	return [f"area '{a}' has no note vault/areas/{a}.md" for a in sorted(missing)]


def check_command_links(root: Path) -> list[str]:
	"""
	This function checks that the slash commands of the mothership are linked
	into at least one agent, so they work in project sessions too.
	"""
	# Every prompt needs a link in one of the agent directories
	problems: list[str] = []
	for prompt in sorted((root / "prompts").glob("*.md")):
		linked: bool = any(
			(Path(d).expanduser() / prompt.name).resolve() == prompt.resolve()
			for d in COMMAND_DIRS
		)
		if not linked:
			problems.append(
				f"/{prompt.stem}: not linked into pi or Claude Code (./setup.sh)"
			)
	return problems


def run_check(root: Path) -> int:
	"""
	This function runs all consistency checks and prints the problems.
	It returns 1 when there is any problem, else 0.
	"""
	projects: list[Project] = load_manifest(manifest_path(root))
	problems: list[str] = (
		check_clones(root, projects)
		+ check_notes(root, projects)
		+ check_areas(root, projects)
		+ check_command_links(root)
	)
	for problem in problems:
		print(problem)
	if not problems:
		print(
			f"ok: {len(projects)} projects, manifest, clones, notes, areas and "
			"commands agree"
		)
	return 1 if problems else 0
