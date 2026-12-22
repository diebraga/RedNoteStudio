"""Prepare a RedNote video in Chrome. Publishing stays manual."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
from posting_history import ensure_histories
from naming import video_number
import re
import sqlite3
import subprocess
import sys
from urllib.parse import urlsplit

VIDEOS = Path(__file__).resolve().parent / "Videos"
HOME = Path.home() / "Library/Application Support/RedNoteStudio"
URL = "https://creator.rednote.com/publish/publish?from=menu&target=video"
TITLE = "今天的中文发音挑战"
BODY = "我正在努力学中文！你们觉得我的发音怎么样？有什么建议吗？😊\n#学中文 #中文发音 #多邻国"


def series_title(day, title):
    if day < 1:
        raise ValueError("Series day must be positive")
    topic = re.sub(r"^(?:day\s+\d+\s*[|｜]\s*)+", "", title.strip(), flags=re.I)
    if not re.search(r"[一-鿿]", topic):
        raise ValueError("Provide a Chinese title")
    return f"Day {day} | {topic}"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def log(db, key, name, state):
    db.execute("INSERT INTO events VALUES (?,?,?,datetime('now'))", (key, name, state))


def videos(folder):
    return [p for p in sorted(folder.glob("*.mp4"))
            if not p.is_symlink() and p.is_file() and p.stat().st_size and not p.name.startswith(".")]


def select_video(files, name):
    if name == "latest":
        return max(files, key=lambda p: (p.stat().st_mtime_ns, p.name), default=None)
    if name.isdecimal():
        number = int(name)
        matches = [p for p in files if video_number(p) == number]
        if len(matches) > 1:
            raise ValueError("Duplicate video number. Specify the full filename.")
        return matches[0] if matches else None
    return next((p for p in files if p.name == name), None)


def inspect_video(name):
    """One local lookup for the assistant. Never open a browser or modify history."""
    path = select_video(videos(VIDEOS), name)
    if path is None:
        raise ValueError("No matching MP4.")
    key = digest(path)
    history = HOME / "uploads.sqlite3"
    state = "unverified"
    try:
        history.stat()
    except FileNotFoundError:
        pass
    else:
        db = sqlite3.connect(history.as_uri() + "?mode=ro", uri=True)
        try:
            row = db.execute("SELECT state FROM events WHERE hash=? ORDER BY rowid DESC LIMIT 1",
                             (key,)).fetchone()
            if row:
                state = row[0]
        finally:
            db.close()
    print(json.dumps(dict(path=str(path), sha256=key, state=state), ensure_ascii=False))
    return 0 if state in ("ready", "unverified") else 2


def inventory(db, folder):
    files = [(p, digest(p)) for p in videos(folder)]
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS events(hash TEXT,name TEXT,state TEXT,utc TEXT)")
        states = dict(db.execute("SELECT hash,state FROM events ORDER BY rowid"))
        initial = "ready" if states else "unverified"
        for path, key in files:
            if key not in states:
                log(db, key, path.name, initial)
                states[key] = initial
    return [(p, key, states[key]) for p, key in files]


def change(db, item, state):
    path, key, before = item
    with db:
        db.execute("BEGIN IMMEDIATE")
        current = db.execute("SELECT state FROM events WHERE hash=? ORDER BY rowid DESC LIMIT 1",
                             (key,)).fetchone()[0]
        if current != before or digest(path) != key:
            raise ValueError("Video or history changed. Run list again.")
        log(db, key, path.name, state)
    return path, key, state


def populate(page, path, title, body, reserve):
    field = page.locator('input[type=file][accept*="video" i],input[type=file][accept*="mp4" i]')
    field.first.wait_for(state="attached", timeout=180000)
    if field.count() != 1 or urlsplit(page.url).netloc != "creator.rednote.com" or not page.url.startswith("https://"):
        raise ValueError("Unexpected upload page. No file selected.")
    reserve()
    field.set_input_files(str(path))
    heading = page.locator('input[placeholder*="标题"]:visible,input[placeholder*="title" i]:visible')
    editor = page.locator('.ProseMirror[contenteditable=true]:visible,.ql-editor[contenteditable=true]:visible,textarea[placeholder*="描述"]:visible')
    heading.first.wait_for(timeout=120000)
    editor.first.wait_for(timeout=30000)
    if heading.input_value() or editor.evaluate("e => (e.value || e.innerText || '').trim()"):
        raise ValueError("Existing draft text detected. Review it manually.")
    heading.fill(title)
    editor.fill(body)


def current_chrome(db, item):
    """Use macOS to open the existing browser without reading its profile."""
    path = item[0]
    subprocess.run(["/usr/bin/open", "-a", "Google Chrome", URL], check=True)
    subprocess.run(["/usr/bin/open", "-R", str(path)], check=True)
    print("Check the Chrome account. Drag the selected video to the empty form.")
    print("Copy the title and description above. Publish or save manually.")
    result = input("Result (uploaded, published, draft, pending, or Enter for unchanged): ").strip()
    if result in ("uploaded", "published", "draft", "pending"):
        change(db, item, result)


def upload(db, item, args):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise ValueError("Install the upload dependencies using the README first.") from exc
    path = item[0]
    with sync_playwright() as pw:
        browser = pw.chromium.launch_persistent_context(str(HOME / "chrome-profile"),
                                                       channel="chrome", headless=False)
        try:
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.goto(URL, wait_until="domcontentloaded")
            print("Sign in if needed. Check the account and open an empty video form.")
            if input("Type SEND to transfer " + path.name + " to RedNote: ") != "SEND":
                return
            try:
                populate(page, path, args.title, args.description, lambda: change(db, item, "pending"))
                print("Fields filled. Verify processing, text and hashtags. Publish manually in Chrome.")
            except Exception as exc:
                print("Preparation incomplete:", exc)
                print("Check Chrome before retrying. No automatic retry.")
                raise
            finally:
                input("Finish or save your draft in Chrome, then press Enter to close Chrome. ")
            result = input("Confirmed on RedNote? Type published or draft, otherwise Enter: ")
            if result in ("published", "draft"):
                change(db, (path, item[1], "pending"), result)
        finally:
            browser.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("list", "history", "status"):
        sub.add_parser(name)
    check = sub.add_parser("inspect", help="Read one MP4 and local status without starting Chrome")
    check.add_argument("video", help="number, filename or latest")
    mark = sub.add_parser("mark")
    mark.add_argument("--sha256", help="Refuse to mark a replaced file")
    mark.add_argument("video")
    mark.add_argument("state", choices=["published", "draft", "pending", "uploaded", "ready", "unverified"])
    send = sub.add_parser("upload")
    send.add_argument("video", nargs="?")
    mode = send.add_mutually_exclusive_group()
    mode.add_argument("--playwright", action="store_true", help="Opt into a separate Chrome profile")
    mode.add_argument("--current", action="store_true",
                      help="Open your regular Chrome and reveal the file for manual drag and drop")
    send.add_argument("--day", required=True, type=int, help="Series day from posting history")
    send.add_argument("--title", default=TITLE)
    send.add_argument("--description", default=BODY)
    args = parser.parse_args(argv)
    previous = os.umask(0o077)
    try:
        if args.action == "upload":
            args.title = series_title(args.day, args.title)
        if args.action not in ("inspect", "list", "history", "status"):
            ensure_histories(VIDEOS.parent)
        if args.action == "inspect":
            return inspect_video(args.video)
        HOME.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(HOME / "uploads.sqlite3")
        items = inventory(db, VIDEOS)
        if args.action == "history":
            for row in db.execute("SELECT utc,name,state,substr(hash,1,10) FROM events ORDER BY rowid"):
                print(*row)
        elif args.action == "list":
            for path, key, state in items:
                print(path.name, state, key[:10])
        elif args.action == "status":
            print(len(items), "local files.", dict(Counter(dict((k,s) for _,k,s in items).values())))
        else:
            name = args.video
            target = select_video([i[0] for i in items], name) if name else None
            item = next((i for i in items if (i[0] == target if name else i[2] == "ready")), None)
            if not item:
                raise ValueError("No matching video. Check list and mark a verified unsent video ready.")
            if args.action == "mark":
                if args.sha256 and args.sha256 != item[1]:
                    raise ValueError("File changed. History left unchanged.")
                change(db, item, args.state)
                print(item[0].name, args.state)
            elif item[2] not in ("ready", "unverified"):
                raise ValueError("Already tracked. Check RedNote before marking ready again.")
            else:
                print(item[0].name, item[2], args.title, args.description, sep="\n")
                if not args.playwright:
                    current_chrome(db, item)
                else:
                    upload(db, item, args)
    except (Exception, KeyboardInterrupt) as exc:
        print("Stopped:", exc, file=sys.stderr)
        return 1
    finally:
        os.umask(previous)
    return 0
