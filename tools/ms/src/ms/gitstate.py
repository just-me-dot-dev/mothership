#!/usr/bin/env -S uv run

import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RepoState:
	"""
	This class holds the live git state of one local clone.
	Ahead and behind are None when the branch has no upstream.
	"""

	branch: str
	dirty: int
	ahead: int | None
	behind: int | None
	last_date: str
	last_subject: str
	fetch_failed: bool = False


def git(repo: Path, *args: str) -> str | None:
	"""
	This function runs a git command in a repository and returns its stdout.
	It returns None when the command fails.
	"""
	result: subprocess.CompletedProcess[str] = subprocess.run(
		["git", "-C", str(repo), *args],
		capture_output=True,
		text=True,
	)
	if result.returncode != 0:
		return None
	return result.stdout.strip()


def is_repo(path: Path) -> bool:
	"""
	This function tells whether a path is the top level of a git repository.
	"""
	return (path / ".git").exists()


def remote_url(repo: Path) -> str | None:
	"""
	This function returns the url of the origin remote, or None if it has none.
	"""
	return git(repo, "remote", "get-url", "origin")


def fetch(repo: Path) -> bool:
	"""
	This function fetches the origin remote and tells whether that worked.
	"""
	return git(repo, "fetch", "--quiet", "origin") is not None


def ahead_behind(repo: Path) -> tuple[int | None, int | None]:
	"""
	This function returns how many commits the branch is ahead of and behind
	its upstream. Both values are None when there is no upstream.
	"""
	counts: str | None = git(repo, "rev-list", "--left-right", "--count", "@{u}...HEAD")
	if counts is None:
		return None, None
	behind, ahead = (int(part) for part in counts.split())
	return ahead, behind


def read_state(repo: Path) -> RepoState:
	"""
	This function collects the live git state of a local clone.
	"""
	# Branch and working tree
	branch: str = git(repo, "branch", "--show-current") or "(detached)"
	porcelain: str = git(repo, "status", "--porcelain") or ""
	dirty: int = len([line for line in porcelain.splitlines() if line])

	# Upstream distance
	ahead, behind = ahead_behind(repo)

	# Last commit
	last: str = git(repo, "log", "-1", "--format=%cs%x09%s") or "\t(no commits)"
	last_date, _, last_subject = last.partition("\t")
	return RepoState(branch, dirty, ahead, behind, last_date, last_subject)
