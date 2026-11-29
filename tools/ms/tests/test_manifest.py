#!/usr/bin/env -S uv run

from pathlib import Path

import pytest

from ms.manifest import Project, append_project, load_manifest

SAMPLE: str = """
[[project]]
name = "blog"
remote = "git@github.com:you/blog.git"
area = "blog"
status = "active"
local = true
description = "The blog."
"""


def make_project(name: str) -> Project:
	"""
	This function returns a valid project with the given name.
	"""
	return Project(name, f"git@x:{name}.git", "tools", "idea", False, 'Says "hi".')


def test_load_reads_all_fields(tmp_path: Path) -> None:
	"""
	Loading the sample returns one fully populated project.
	"""
	path: Path = tmp_path / "projects.toml"
	path.write_text(SAMPLE)
	assert load_manifest(path) == [
		Project(
			"blog", "git@github.com:you/blog.git", "blog", "active", True, "The blog."
		)
	]


def test_append_round_trips(tmp_path: Path) -> None:
	"""
	An appended project, including quotes in the description, reads back equal.
	"""
	path: Path = tmp_path / "projects.toml"
	path.write_text(SAMPLE)
	append_project(path, make_project("new-thing"))
	assert load_manifest(path)[-1] == make_project("new-thing")


def test_append_rejects_duplicates(tmp_path: Path) -> None:
	"""
	Appending an existing name raises ValueError.
	"""
	path: Path = tmp_path / "projects.toml"
	path.write_text(SAMPLE)
	with pytest.raises(ValueError):
		append_project(path, make_project("blog"))


def test_unknown_status_is_rejected(tmp_path: Path) -> None:
	"""
	A status outside the allowed list raises ValueError.
	"""
	path: Path = tmp_path / "projects.toml"
	path.write_text(SAMPLE.replace('"active"', '"someday"'))
	with pytest.raises(ValueError):
		load_manifest(path)
