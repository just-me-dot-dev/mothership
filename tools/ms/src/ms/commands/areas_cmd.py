#!/usr/bin/env -S uv run

from pathlib import Path

from ms.manifest import Project, load_manifest
from ms.paths import hub_note_path, manifest_path, vault_dir

MARKER: str = "## Projects"


def project_line(root: Path, project: Project) -> str:
	"""
	This function renders one project as a list item of an area note. Projects
	with a hub note are linked.
	"""
	name: str = project.name
	if hub_note_path(root, project.name).exists():
		name = f"[[projects/{project.name}|{project.name}]]"
	where: str = "" if project.local else ", not cloned here"
	desc: str = f": {project.description}" if project.description else ""
	return f"- {name} ({project.status}{where}){desc}"


def render_area(root: Path, text: str, projects: list[Project]) -> str:
	"""
	This function replaces the generated project list at the end of an area
	note. Everything above the marker heading is kept as written.
	"""
	head: str = text.split(MARKER)[0].rstrip("\n") + "\n\n"
	lines: list[str] = [project_line(root, p) for p in projects]
	body: str = "\n".join(lines) if lines else "- None right now"
	return f"{head}{MARKER}\n\n{body}\n"


def run_areas(root: Path) -> int:
	"""
	This function regenerates the project list of every area note from the
	manifest and reports areas without a note. It returns the exit code.
	"""
	# Rewrite every area note
	projects: list[Project] = load_manifest(manifest_path(root))
	area_dir: Path = vault_dir(root) / "areas"
	for note in sorted(area_dir.glob("*.md")):
		members: list[Project] = [p for p in projects if p.area == note.stem]
		note.write_text(render_area(root, note.read_text(), members))

	# Report areas without a note
	missing: set[str] = {p.area for p in projects} - {
		n.stem for n in area_dir.glob("*.md")
	}
	for area in sorted(missing):
		print(f"area '{area}' has no note vault/areas/{area}.md")
	return 1 if missing else 0
