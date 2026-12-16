#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
label=local.webmirror.rednotestudio
domain="gui/$(id -u)"
plist="$HOME/Library/LaunchAgents/$label.plist"
cache="$HOME/Library/Application Support/RedNoteStudio"
mkdir -p "$HOME/Library/LaunchAgents" "$cache"
for bin in ffmpeg ffprobe tesseract whisper-cli swiftc; do
  command -v "$bin" >/dev/null || { echo "Missing $bin"; exit 1; }
done
test -s "$HOME/.cache/openwhispr/whisper-models/ggml-base.bin" || { echo 'Missing Whisper base model'; exit 1; }
/usr/bin/python3 -B - "$plist" "$label" "$cache" <<'PY'
import os,plistlib,sys
from pathlib import Path
import numpy,PIL,scipy
p,label,cache=sys.argv[1:]
job=dict(Label=label,ProgramArguments=['/usr/bin/python3','-Bu',str(Path.cwd()/'studio.py'),'--watch'],
         EnvironmentVariables={'PATH':os.environ['PATH']},RunAtLoad=True,KeepAlive=True,
         ThrottleInterval=30,StandardOutPath=cache+'/studio.log',StandardErrorPath=cache+'/studio.log')
Path(p).write_bytes(plistlib.dumps(job))
PY
launchctl bootout "$domain/$label" 2>/dev/null || true
launchctl bootstrap "$domain" "$plist"
sleep 3
launchctl print "$domain/$label" | grep 'state = running'
test -f "$cache/enabled" || { echo "Check $cache/studio.log"; exit 1; }
echo "RedNote Studio is watching Downloads/Bubblegum Videos."
