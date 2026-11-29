#!/usr/bin/env -S uv run

import subprocess
from pathlib import Path

from ms.gitstate import read_state
from ms.notes import fill_template

TEMPLATE: str = """---
owner: agent
area:
status:
---
# {{title}}
Created {{date}}.
"""


def test_fill_template_sets_empty_keys_only() -> None:
	"""
	Empty frontmatter keys get values; filled keys and the title are handled.
	"""
	text: str = fill_template(TEMPLATE, "demo", {"area": "blog", "owner": "user"})
	assert "area: blog" in text
	assert "owner: agent" in text
	assert "status:" in text
	assert "# demo" in text
	assert "{{date}}" not in text


def test_read_state_of_fresh_repo(tmp_path: Path) -> None:
	"""
	A repo with one commit and one untracked file reads as dirty, no upstream.
	"""

	# Build a repo
	def run(*args: str) -> None:
		"""
		This function runs git in the temporary repository.
		"""
		subprocess.run(
			["git", "-C", str(tmp_path), *args], check=True, capture_output=True
		)

	run("init", "-b", "main")
	run(
		"-c",
		"user.name=t",
		"-c",
		"user.email=t@t",
		"commit",
		"--allow-empty",
		"-m",
		"first",
	)
	(tmp_path / "new.txt").write_text("x")

	# Check the state
	state = read_state(tmp_path)
	assert state.branch == "main"
	assert state.dirty == 1
	assert state.ahead is None
	assert state.last_subject == "first"
