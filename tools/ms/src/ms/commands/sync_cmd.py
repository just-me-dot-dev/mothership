#!/usr/bin/env -S uv run

import subprocess
from pathlib import Path

from ms.gitstate import is_repo
from ms.manifest import Project, load_manifest
from ms.paths import manifest_path, projects_dir


def clone(project: Project, target: Path) -> bool:
	"""
	This function clones a project into the target directory and tells whether
	that worked.
	"""
	result: subprocess.CompletedProcess[bytes] = subprocess.run(
		["git", "clone", "--quiet", project.remote, str(target)]
	)
	return result.returncode == 0


def run_sync(root: Path) -> int:
	"""
	This function clones every local project that is missing and reports
	directories in projects/ that the manifest does not know.
	It returns 1 when a clone failed, else 0.
	"""
	# Clone what is missing
	projects: list[Project] = load_manifest(manifest_path(root))
	base: Path = projects_dir(root)
	base.mkdir(exist_ok=True)
	failed: int = 0
	for project in (p for p in projects if p.local):
		target: Path = project.directory(base)
		if is_repo(target):
			continue
		if not project.remote:
			print(
				f"{project.name}: local only, no remote to clone from. It only "
				"exists on the machine where it was made; give it a remote to "
				"back it up"
			)
			failed += 1
			continue
		print(f"cloning {project.name} ...")
		if not clone(project, target):
			print(f"  FAILED: {project.remote}")
			failed += 1

	# Report unknown directories
	known: set[str] = {p.name for p in projects}
	for entry in sorted(base.iterdir()):
		if entry.is_dir() and entry.name not in known:
			print(f"not in manifest: projects/{entry.name}")
	return 1 if failed else 0
