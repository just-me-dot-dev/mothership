#!/usr/bin/env -S uv run

import argparse
import sys
from pathlib import Path

from ms.commands.areas_cmd import run_areas
from ms.commands.check_cmd import run_check
from ms.commands.list_cmd import run_list
from ms.commands.new_cmd import run_new
from ms.commands.status_cmd import run_status
from ms.commands.sync_cmd import run_sync
from ms.manifest import STATUSES
from ms.paths import mothership_root


def build_parser() -> argparse.ArgumentParser:
	"""
	This function builds the argument parser with all subcommands.
	"""
	parser: argparse.ArgumentParser = argparse.ArgumentParser(
		prog="ms", description="Mothership control: projects, status, sync."
	)
	sub = parser.add_subparsers(dest="command", required=True)

	# ms list
	p_list = sub.add_parser("list", help="list projects from the manifest")
	p_list.add_argument("--area")
	p_list.add_argument("--status", choices=STATUSES)

	# ms status
	p_status = sub.add_parser("status", help="live git state of all local projects")
	p_status.add_argument("--fetch", action="store_true", help="git fetch first")
	p_status.add_argument("--write", action="store_true", help="write vault/status.md")

	# ms sync
	sub.add_parser("sync", help="clone missing local projects")

	# ms new
	p_new = sub.add_parser("new", help="add a project: clone a remote or start one")
	p_new.add_argument("name")
	p_new.add_argument("--area", required=True)
	p_new.add_argument("--description", required=True)
	p_new.add_argument("--remote", default="", help="git url to clone (optional)")

	# ms areas
	sub.add_parser("areas", help="regenerate the project lists of the area notes")

	# ms check
	sub.add_parser("check", help="check manifest, clones, notes and command links")

	# ms root
	sub.add_parser("root", help="print the directory of the mothership")
	return parser


def main() -> None:
	"""
	This function parses the command line and runs the chosen subcommand.
	"""
	args: argparse.Namespace = build_parser().parse_args()
	root: Path = mothership_root()

	# Dispatch
	if args.command == "list":
		code: int = run_list(root, args.area, args.status)
	elif args.command == "status":
		code = run_status(root, args.fetch, args.write)
	elif args.command == "sync":
		code = run_sync(root)
	elif args.command == "new":
		code = run_new(root, args.name, args.area, args.description, args.remote)
	elif args.command == "areas":
		code = run_areas(root)
	elif args.command == "root":
		print(root)
		code = 0
	else:
		code = run_check(root)
	sys.exit(code)
