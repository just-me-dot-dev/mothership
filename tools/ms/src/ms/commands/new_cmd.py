#!/usr/bin/env -S uv run

import subprocess
from pathlib import Path

from ms.commands.sync_cmd import clone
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


def run_new(root: Path, name: str, area: str, description: str, remote: str) -> int:
	"""
	This function adds a project to the mothership: it clones the remote, or
	starts a fresh local repository when there is none, then writes the manifest
	entry and the hub note. It returns the exit code.
	"""
	# Validate before touching anything
	if name != name.lower() or " " in name:
		print("project names are lower case without spaces")
		return 2
	if any(p.name == name for p in load_manifest(manifest_path(root))):
		print(f"project '{name}' already exists in the manifest")
		return 2
	target: Path = projects_dir(root) / name
	if target.exists():
		print(f"projects/{name} already exists; move it away or pick another name")
		return 2
	project: Project = Project(
		name=name,
		remote=remote,
		area=area,
		status="active",
		local=True,
		description=description,
	)

	# Clone the remote, or start a new repository
	ok: bool = clone(project, target) if remote else init_repo(target)
	if not ok:
		print(f"could not create projects/{name}")
		return 1

	# Register the project in the mothership
	append_project(manifest_path(root), project)
	template: Path = vault_dir(root) / "_templates" / "project.md"
	write_hub_note(template, hub_note_path(root, name), project)
	print(f"created projects/{name} and vault/projects/{name}.md")
	return 0
