#!/bin/sh
# Set up the mothership on this machine: put `ms` on the PATH and link the slash
# commands (/note, /ask, /wrapup, ...) into pi and Claude Code. Safe to run again.
set -eu

root=$(cd "$(dirname "$0")" && pwd)

# Check the tools we need
for tool in git uv; do
	if ! command -v "$tool" >/dev/null 2>&1; then
		echo "missing: $tool. Install it first (uv: https://docs.astral.sh/uv/)."
		exit 1
	fi
done

# Put ms on the PATH
mkdir -p "$HOME/.local/bin"
ms_link="$HOME/.local/bin/ms"
if [ -e "$ms_link" ] && [ "$(readlink "$ms_link" || true)" != "$root/bin/ms" ]; then
	echo "skipped $ms_link: another ms is installed there, remove it first"
else
	ln -sfn "$root/bin/ms" "$ms_link"
	echo "linked $ms_link"
fi
case ":$PATH:" in
*":$HOME/.local/bin:"*) ;;
*) echo "note: add ~/.local/bin to your PATH, e.g. in ~/.zshrc: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac

# Link every prompt into one agent's command directory
link_prompts() {
	agent_home=$1
	dir=$2
	[ -d "$agent_home" ] || return 0
	if [ -L "$dir" ]; then
		echo "skipped $dir: it is a symlink to another folder, link the files by hand"
		return 0
	fi
	mkdir -p "$dir"
	for prompt in "$root"/prompts/*.md; do
		target="$dir/$(basename "$prompt")"
		if [ -e "$target" ] && [ "$(readlink "$target" || true)" != "$prompt" ]; then
			echo "skipped $target: a command with that name exists already"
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
echo "Done. Start your agent in $root and type: /note hello mothership"
