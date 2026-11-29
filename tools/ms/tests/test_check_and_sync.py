#!/usr/bin/env -S uv run

from pathlib import Path

import pytest

from ms.commands.check_cmd import check_areas
from ms.commands.sync_cmd import run_sync
from ms.manifest import Project


def make_project(name: str, area: str, remote: str) -> Project:
	"""
	This function returns a local project for the tests.
	"""
	return Project(
		name=name,
		remote=remote,
		area=area,
		status="active",
		local=True,
		description="",
	)


def test_check_reports_areas_without_note(tmp_path: Path) -> None:
	"""
	A project in an area without a note is a problem for ms check.
	"""
	# Build a vault with one area note
	(tmp_path / "vault" / "areas").mkdir(parents=True)
	(tmp_path / "vault" / "areas" / "tools.md").write_text("# tools\n")

	# Check one known and one unknown area
	projects: list[Project] = [
		make_project("a", "tools", ""),
		make_project("b", "nonsense", ""),
	]
	assert check_areas(tmp_path, projects) == [
		"area 'nonsense' has no note vault/areas/nonsense.md"
	]


def test_sync_explains_local_only_projects(
	tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
	"""
	A local project without remote cannot be restored, and sync says why.
	"""
	# Build a mothership with one local-only project that is not cloned
	(tmp_path / "projects.toml").write_text(
		'[[project]]\nname = "recipe-box"\nremote = ""\narea = "tools"\n'
		'status = "active"\nlocal = true\ndescription = ""\n'
	)

	# Sync it
	assert run_sync(tmp_path) == 1
	assert "recipe-box: local only, no remote to clone from" in capsys.readouterr().out
