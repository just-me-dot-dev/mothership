#!/bin/sh
# Set up the mothership on this machine: put `ms` on the PATH and link the slash
# commands (/note, /ask, /wrapup, ...) into pi and Claude Code. Safe to run again.
set -eu

root=$(cd "$(dirname "$0")" && pwd)

# Check the tools we need
if ! command -v git >/dev/null 2>&1; then
	echo "missing: git. Install it first."
	exit 1
fi
if ! command -v uv >/dev/null 2>&1; then
	echo "missing: uv. Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh"
	echo "(or: brew install uv), then open a new terminal and run ./setup.sh again."
	exit 1
fi

# Warn when this copy still pushes to the public blueprint
case "$(git -C "$root" remote get-url origin 2>/dev/null || true)" in
*just-me-dot-dev/mothership*)
	echo "warning: origin still points to the public blueprint. Your mothership will"
	echo "  know all your projects: create an empty PRIVATE repo, then run"
	echo "  git remote set-url origin <url-of-your-private-repo>"
	echo
	;;
esac

# Put ms on the PATH
mkdir -p "$HOME/.local/bin"
ms_link="$HOME/.local/bin/ms"
if [ -e "$ms_link" ] && [ "$(readlink "$ms_link" || true)" != "$root/bin/ms" ]; then
	echo "skipped $ms_link: another ms is installed there, remove it first"
else
	ln -sfn "$root/bin/ms" "$ms_link"
	echo "linked $ms_link"
fi
path_ok=yes
case ":$PATH:" in
*":$HOME/.local/bin:"*) ;;
*)
	path_ok=no
	echo "note: ~/.local/bin is not on your PATH, so ms is not found yet. Add this line"
	echo "  to ~/.zshrc (or ~/.bashrc): export PATH=\"\$HOME/.local/bin:\$PATH\""
	;;
esac

# Link every prompt into one agent's command directory
agents=0
skipped=0
link_prompts() {
	agent_home=$1
	dir=$2
	[ -d "$agent_home" ] || return 0
	agents=$((agents + 1))
	if [ -L "$dir" ]; then
		echo "skipped $dir: it is a symlink to another folder, link the files by hand"
		skipped=$((skipped + 1))
		return 0
	fi
	mkdir -p "$dir"
	for prompt in "$root"/prompts/*.md; do
		target="$dir/$(basename "$prompt")"
		if [ -e "$target" ] && [ "$(readlink "$target" || true)" != "$prompt" ]; then
			echo "skipped $target: a command with that name exists already"
			skipped=$((skipped + 1))
			continue
		fi
		ln -sfn "$prompt" "$target"
		echo "linked $target"
	done
}
link_prompts "$HOME/.pi/agent" "$HOME/.pi/agent/prompts"
link_prompts "$HOME/.claude" "$HOME/.claude/commands"

# Check the result
echo
"$root/bin/ms" check || true
echo
if [ "$agents" -eq 0 ]; then
	echo "Not done: no pi or Claude Code found, so no slash commands are linked."
	echo "Start your agent once (it creates its folder), then run ./setup.sh again."
elif [ "$skipped" -gt 0 ]; then
	echo "Not done: $skipped command(s) skipped, see above. Link them by hand or rename"
	echo "yours, then run ./setup.sh again."
elif [ "$path_ok" = no ]; then
	echo "Almost done: add the PATH line above, open a new terminal, then start your"
	echo "agent in $root and type: /note hello mothership"
else
	echo "Done. Start your agent in $root and type: /note hello mothership"
fi
