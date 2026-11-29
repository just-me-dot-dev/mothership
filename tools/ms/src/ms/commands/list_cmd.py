#!/usr/bin/env -S uv run

from pathlib import Path

from ms.manifest import Project, load_manifest
from ms.paths import manifest_path


def run_list(root: Path, area: str | None, status: str | None) -> int:
	"""
	This function prints the projects of the manifest, optionally filtered by
	area and status. It returns the exit code.
	"""
	# Filter
	projects: list[Project] = load_manifest(manifest_path(root))
	if area:
		projects = [p for p in projects if p.area == area]
	if status:
		projects = [p for p in projects if p.status == status]

	# Print aligned rows
	width: int = max((len(p.name) for p in projects), default=4)
	for p in projects:
		where: str = "local" if p.local else "remote"
		print(
			f"{p.name:<{width}}  {p.area:<12} {p.status:<11} {where:<6}  "
			f"{p.description}"
		)
	return 0
