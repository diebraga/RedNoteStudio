#!/bin/zsh
set -eu
label=local.webmirror.rednotestudio
launchctl bootout "gui/$(id -u)/$label" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$label.plist"
echo "Automatic editing disabled. Recordings and exports are unchanged."
