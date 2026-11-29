#!/usr/bin/env -S uv run

import subprocess
from pathlib import Path

from ms.commands.sync_cmd import clone
from ms.gitstate import is_repo, remote_url
from ms.manifest import Project, append_project, load_manifest
from ms.notes import write_hub_note
from ms.paths import hub_note_path, manifest_path, projects_dir, vault_dir


def init_repo(target: Path) -> bool:
	"""
	This function creates an empty git repository with a main branch and tells
	whether that worked.
	"""
	target.mkdir(parents=True)
	result: subprocess.CompletedProcess[bytes] = subprocess.run(
		["git", "init", "--quiet", "-b", "main", str(target)]
	)
	return result.returncode == 0


def known_areas(root: Path) -> list[str]:
	"""
	This function returns the areas that have a note in vault/areas/.
	"""
	return sorted(note.stem for note in (vault_dir(root) / "areas").glob("*.md"))


def run_new(root: Path, name: str, area: str, description: str, remote: str) -> int:
	"""
	This function adds a project to the mothership: it adopts a repository that
	already sits in projects/<name>, clones the remote, or starts a fresh local
	repository, then writes the manifest entry and the hub note. It returns the
	exit code.
	"""
	# Validate before touching anything
	if name != name.lower() or " " in name:
		print("project names are lower case without spaces")
		return 2
	areas: list[str] = known_areas(root)
	if area not in areas:
		print(
			f"area '{area}' has no note vault/areas/{area}.md; use one of: "
			f"{', '.join(areas) or 'none yet'}, or write the area note first"
		)
		return 2
	if any(p.name == name for p in load_manifest(manifest_path(root))):
		print(f"project '{name}' already exists in the manifest")
		return 2
	target: Path = projects_dir(root) / name
	adopt: bool = is_repo(target)
	if target.exists() and not adopt:
		print(f"projects/{name} exists but is not a git repository; run git init there")
		return 2
	if adopt and not remote:
		remote = remote_url(target) or ""
	project: Project = Project(
		name=name,
		remote=remote,
		area=area,
		status="active",
		local=True,
		description=description,
	)

	# Adopt the folder, clone the remote, or start a new repository
	if adopt:
		ok: bool = True
	elif remote:
		ok = clone(project, target)
	else:
		ok = init_repo(target)
	if not ok:
		print(f"could not create projects/{name}")
		return 1

	# Register the project in the mothership
	append_project(manifest_path(root), project)
	template: Path = vault_dir(root) / "_templates" / "project.md"
	write_hub_note(template, hub_note_path(root, name), project)
	verb: str = "adopted" if adopt else "created"
	print(f"{verb} projects/{name} and wrote vault/projects/{name}.md")
	return 0
