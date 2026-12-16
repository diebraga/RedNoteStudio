#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
echo 'Drag a Bubblegum WebM or session folder here and press Return.'
read -r entry
exec /usr/bin/python3 -Bu studio.py "${(Q)entry% }"
