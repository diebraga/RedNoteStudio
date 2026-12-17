"""Shared numbering for RedNote exports and CLI lookups."""
from datetime import datetime, timezone
import re


def video_number(path):
    match = re.fullmatch(r'vid-([0-9]+)(?:-[0-9]{4}-[0-9]{2}-[0-9]{2})?\.mp4', path.name)
    return int(match[1]) if match else None


def recording_day(source):
    match = re.match(r'bubblegum-([0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9]{6})(?=[.-]|$)', source.name)
    if match:
        try:
            stamp = datetime.strptime(match[1], '%Y-%m-%d-%H%M%S')
            return stamp.replace(tzinfo=timezone.utc).astimezone().date()
        except ValueError:
            pass
    media = source / 'screen.webm' if source.is_dir() else source
    return datetime.fromtimestamp(media.stat().st_mtime).date()


def next_export(folder, source):
    highest = max((video_number(p) or 0 for p in folder.glob('vid-*.mp4')), default=0)
    return folder / f'vid-{highest + 1:05d}-{recording_day(source)}.mp4'
