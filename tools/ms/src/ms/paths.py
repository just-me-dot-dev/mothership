#!/usr/bin/env -S uv run

import os
from pathlib import Path


def mothership_root() -> Path:
	"""
	This function returns the root directory of the mothership.
	The environment variable MOTHERSHIP_ROOT overrides the default, which is the
	directory four levels above this file.
	"""
	override: str | None = os.environ.get("MOTHERSHIP_ROOT")
	if override:
		return Path(override).expanduser().resolve()
	return Path(__file__).resolve().parents[4]


def manifest_path(root: Path) -> Path:
	"""
	This function returns the path of the project manifest.
	"""
	return root / "projects.toml"


def projects_dir(root: Path) -> Path:
	"""
	This function returns the directory that holds the project clones.
	"""
	return root / "projects"


def vault_dir(root: Path) -> Path:
	"""
	This function returns the directory of the vault.
	"""
	return root / "vault"


def hub_note_path(root: Path, name: str) -> Path:
	"""
	This function returns the path of the hub note of a project.
	"""
	return vault_dir(root) / "projects" / f"{name}.md"
