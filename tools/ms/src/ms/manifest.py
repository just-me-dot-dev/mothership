#!/usr/bin/env -S uv run

import json
import tomllib
from dataclasses import dataclass
from pathlib import Path

STATUSES: tuple[str, ...] = (
	"active",
	"maintenance",
	"paused",
	"idea",
	"archived",
	"unknown",
)


@dataclass(frozen=True)
class Project:
	"""
	This class describes one project entry of the manifest.
	"""

	name: str
	remote: str
	area: str
	status: str
	local: bool
	description: str

	def directory(self, projects: Path) -> Path:
		"""
		This method returns the directory of the local clone of the project.
		"""
		return projects / self.name


def parse_project(raw: dict[str, object]) -> Project:
	"""
	This function turns one raw manifest table into a Project.
	It raises ValueError when a field is missing or the status is unknown.
	The remote may be empty for a project that only lives on this machine.
	"""
	# Check required fields
	for key in ("name", "area", "status"):
		if not isinstance(raw.get(key), str) or not raw[key]:
			raise ValueError(f"project entry without '{key}': {raw}")

	# Check the status
	status: str = str(raw["status"])
	if status not in STATUSES:
		raise ValueError(f"{raw['name']}: unknown status '{status}'")

	return Project(
		name=str(raw["name"]),
		remote=str(raw.get("remote", "")),
		area=str(raw["area"]),
		status=status,
		local=bool(raw.get("local", False)),
		description=str(raw.get("description", "")),
	)


def load_manifest(path: Path) -> list[Project]:
	"""
	This function reads the manifest and returns all projects in file order.
	It raises ValueError when two projects share a name.
	"""
	# Parse the file
	with path.open("rb") as handle:
		data: dict[str, object] = tomllib.load(handle)
	raw_projects: object = data.get("project", [])
	if not isinstance(raw_projects, list):
		raise ValueError("'project' must be an array of tables")
	projects: list[Project] = [parse_project(raw) for raw in raw_projects]

	# Reject duplicate names
	seen: set[str] = set()
	for project in projects:
		if project.name in seen:
			raise ValueError(f"duplicate project name '{project.name}'")
		seen.add(project.name)
	return projects


def render_project(project: Project) -> str:
	"""
	This function renders a project as a TOML table for the manifest.
	"""
	return "\n".join(
		[
			"[[project]]",
			f"name = {json.dumps(project.name)}",
			f"remote = {json.dumps(project.remote)}",
			f"area = {json.dumps(project.area)}",
			f"status = {json.dumps(project.status)}",
			f"local = {'true' if project.local else 'false'}",
			f"description = {json.dumps(project.description)}",
		]
	)


def append_project(path: Path, project: Project) -> None:
	"""
	This function appends a new project to the manifest file.
	It raises ValueError when the name is taken.
	"""
	# Refuse duplicates
	if any(p.name == project.name for p in load_manifest(path)):
		raise ValueError(f"project '{project.name}' already exists")

	# Append the table after one blank line
	text: str = path.read_text()
	if not text.endswith("\n"):
		text += "\n"
	path.write_text(text + "\n" + render_project(project) + "\n")
