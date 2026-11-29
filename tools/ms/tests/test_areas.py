#!/usr/bin/env -S uv run

from pathlib import Path

from ms.commands.areas_cmd import render_area
from ms.manifest import Project


def test_render_keeps_head_and_replaces_list(tmp_path: Path) -> None:
	"""
	Text above the marker survives; the old list is replaced by the manifest.
	"""
	note: str = "# home\n\nHand written.\n\n## Projects\n\n- old entry\n"
	project: Project = Project(
		"cameras", "git@x:c.git", "home", "active", False, "Cams."
	)
	text: str = render_area(tmp_path, note, [project])
	assert "Hand written." in text
	assert "old entry" not in text
	assert text.endswith("## Projects\n\n- cameras (active, not cloned here): Cams.\n")


def test_render_empty_area(tmp_path: Path) -> None:
	"""
	An area without projects says so.
	"""
	assert render_area(tmp_path, "# x\n", []).endswith("- None right now\n")
