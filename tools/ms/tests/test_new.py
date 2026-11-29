#!/usr/bin/env -S uv run

import subprocess
from pathlib import Path

from ms.commands.new_cmd import run_new
from ms.manifest import load_manifest

TEMPLATE: str = """---
owner: agent
area:
status:
remote:
path:
---
# {{title}}

{{description}}
"""


def make_root(tmp_path: Path) -> Path:
	"""
	This function builds an empty mothership with a manifest and a template.
	"""
	(tmp_path / "projects").mkdir()
	(tmp_path / "vault" / "_templates").mkdir(parents=True)
	(tmp_path / "vault" / "_templates" / "project.md").write_text(TEMPLATE)
	(tmp_path / "vault" / "areas").mkdir()
	(tmp_path / "vault" / "areas" / "tools.md").write_text("# tools\n")
	(tmp_path / "projects.toml").write_text("")
	return tmp_path


def test_new_without_remote_starts_a_repo(tmp_path: Path) -> None:
	"""
	A project without a remote gets a fresh repo, a manifest entry and a hub note.
	"""
	root: Path = make_root(tmp_path)
	assert run_new(root, "recipe-box", "tools", "Recipes.", "") == 0
	assert (root / "projects" / "recipe-box" / ".git").exists()
	assert load_manifest(root / "projects.toml")[0].remote == ""
	note: str = (root / "vault" / "projects" / "recipe-box.md").read_text()
	assert "area: tools" in note
	assert "Recipes." in note


def test_new_rejects_bad_names(tmp_path: Path) -> None:
	"""
	Upper case names are refused before anything is created.
	"""
	root: Path = make_root(tmp_path)
	assert run_new(root, "Recipe", "tools", "Recipes.", "") == 2
	assert not (root / "projects" / "Recipe").exists()


def test_new_adopts_a_moved_repo(tmp_path: Path) -> None:
	"""
	A repo already moved into projects/ is registered with its own remote.
	"""
	root: Path = make_root(tmp_path)
	repo: Path = root / "projects" / "notes-app"
	subprocess.run(["git", "init", "-q", str(repo)], check=True)
	subprocess.run(
		["git", "-C", str(repo), "remote", "add", "origin", "git@x:notes-app.git"],
		check=True,
	)
	assert run_new(root, "notes-app", "tools", "Notes.", "") == 0
	assert load_manifest(root / "projects.toml")[0].remote == "git@x:notes-app.git"


def test_new_refuses_a_plain_folder(tmp_path: Path) -> None:
	"""
	A folder without git is not adopted.
	"""
	root: Path = make_root(tmp_path)
	(root / "projects" / "loose").mkdir()
	assert run_new(root, "loose", "tools", "Loose.", "") == 2


def test_new_rejects_unknown_area(tmp_path: Path) -> None:
	"""
	An area without a note is refused, so "/new-project my api" cannot create
	the area "api" by accident.
	"""
	root: Path = make_root(tmp_path)
	assert run_new(root, "my", "api", "My API.", "") == 2
	assert not (root / "projects" / "my").exists()
	assert load_manifest(root / "projects.toml") == []
