#!/usr/bin/env -S uv run

import datetime
from pathlib import Path

from ms.manifest import Project


def fill_template(template: str, title: str, values: dict[str, str]) -> str:
	"""
	This function fills a vault note template.
	It replaces {{title}} and {{date}}, and gives empty frontmatter keys such as
	"area:" the value from values.
	"""
	# Template placeholders
	today: str = datetime.date.today().isoformat()
	text: str = template.replace("{{title}}", title).replace("{{date}}", today)

	# Empty frontmatter keys
	lines: list[str] = []
	for line in text.splitlines():
		key: str = line.rstrip().removesuffix(":")
		if line.rstrip().endswith(":") and key in values:
			line = f"{key}: {values[key]}"
		lines.append(line)
	return "\n".join(lines) + "\n"


def write_hub_note(template_path: Path, note_path: Path, project: Project) -> None:
	"""
	This function creates the hub note of a project from the project template.
	It raises FileExistsError when the note already exists.
	"""
	if note_path.exists():
		raise FileExistsError(note_path)
	values: dict[str, str] = {
		"area": project.area,
		"status": project.status,
		"remote": project.remote,
		"path": f"projects/{project.name}",
	}
	text: str = fill_template(template_path.read_text(), project.name, values)
	text = text.replace("{{description}}", project.description)
	note_path.parent.mkdir(parents=True, exist_ok=True)
	note_path.write_text(text)
