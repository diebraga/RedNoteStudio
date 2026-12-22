# RedNote Studio

## Mandarin series titles

Start every proposed or published title with `Day N | 中文标题`. For Instagram and TikTok use that same first line. Write the description in Chinese, refer to the actual clip, and end the prose with a question about pronunciation before relevant hashtags.

The assistant determines N from the private RedNote history in Suivi, including daily logs. Reuse the assigned day for the entire batch, retries and cross-posts. For a new batch use the last confirmed published series day plus one. Check ambiguous or scheduled entries against Creator before assigning a new day. Never count clips or calendar gaps. Supply --day automatically when preparing an upload. Record the day with the filename in the private posting history. This convention does not authorize posting.


Run **Automatic.command** once from this folder on macOS. This registers a per-user LaunchAgent named local.webmirror.rednotestudio at login. Allow Documents and Downloads access if macOS asks. No browser, ChatGPT or WebMirror process needs to remain open for editing. Use **Stop.command** between jobs to unregister. Re-run Automatic after moving this folder.

- Input is ~/Downloads/Bubblegum Videos/. Set that location in Bubblegum. The first run skips existing clips. Only new bubblegum-*.webm recordings and complete five-file session folders are considered. Files must be stable across two polls.
- **Manual.command** accepts a dragged file or session folder. It retries failed edits. The same source will not be exported twice while its recorded output exists.
- Output uses `Videos/vid-00009-2026-12-17.mp4` (example). The number continues across days. The date comes from the Bubblegum save timestamp converted to the Mac’s local time zone at export. If the source name lacks a valid timestamp, the editor uses the modification time of the original media. Older undated files keep their names. Numeric commands such as `./rednote inspect 9` work with both formats. Only final 1080 × 1920 MP4s are saved locally. Do not put these in Git. Originals are never modified. No upload or social posting.
- Logs, temporary processing, the compiled helper and SQLite history reside under ~/Library/Application Support/RedNoteStudio/. If no file appears check studio.log for missing permissions, dependencies or an unsupported lesson. Logs can contain recognized text.
- Requires /usr/bin/python3 with Pillow, NumPy and SciPy, Swift command line tools, FFmpeg, Tesseract and whisper-cli with ~/.cache/openwhispr/whisper-models/ggml-base.bin. The bundled chi_sim.traineddata is from https://github.com/tesseract-ocr/tessdata_fast under Apache 2.0 (LICENSE-tessdata).

Optimized for the portrait Duolingo repeat-after-me layout. Prefer separate tracks and a full-height phone. Legacy mode expects the 2940 × 1912 centered view, warm foreground and lower-right camera used in the dinner recording. Other layouts, lighting, exercises or languages may require manual editing. The editor uses visible Mandarin prompts as practice captions. Pinyin is machine-generated. It is not a pronunciation assessment. Face landmarks or motion are approximate reaction cues. Review the export before posting.

## Prepare a RedNote video in Google Chrome

The editor only writes local files. Run the separate CLI below when you want to send one MP4 to RedNote Creator. You choose the account and publish manually. Neither the editor nor the CLI clicks Publish.

### Editing and sending are separate

Every edit stops after local export. No watcher opens Chrome or sends a file. Ask for an upload separately, for example “Upload the latest video to RedNote”. The assistant follows AGENTS.md to use your signed-in Chrome tab, verify the filename, transfer one file and leave the form open. Publication requires a separate decision. This assisted workflow requires computer access.

### Setup on macOS

Install Google Chrome. Only Playwright mode needs the pip command below. The upload dependency is isolated in the ignored runtime folder. Skip the pip line if runtime is already installed.

```sh
cd ~/Documents/RedNoteStudio
/usr/bin/python3 -m pip install --target runtime -r requirements-upload.txt
./rednote list
```

### Use an existing Chrome login

Run `./rednote upload 8 --day 2` (or `./rednote upload latest --day 6`) to open Creator Center in regular Chrome and reveal the MP4 in Finder. Check that the active Chrome profile is the right one. Drag the selected file to the form, copy the suggested text from Terminal, then record the result in Terminal. Enter alone keeps the previous state. If interrupted after dragging, use `./rednote mark 8 pending` before retrying. This mode does not read cookies, control the tab or send files automatically.

### Optional Playwright mode

Playwright uses its own persistent Chrome profile. Sign in once there even if regular Chrome is already signed in. Existing Edge profiles are left untouched.

1. Compare the initial list against your posts and drafts in RedNote Creator. Record any existing posts with `./rednote mark 2 published` or drafts with `./rednote mark 3 draft`. These commands only update local history.
2. Run `./rednote upload 6 --day 2 --playwright` for vid-00006.mp4. A filename such as `./rednote upload lesson.mp4 --day 6` also works. The terminal previews a preset Chinese title and a request for pronunciation feedback. Customize them with `--title '北京的四季' --description '我的发音怎么样？ #学中文'`.
3. Sign in to the dedicated Chrome profile and make sure the right account and an empty video form are visible. Type SEND in Terminal to start transferring this file. Any other input cancels. Selecting the file can start a remote upload immediately.
4. Check processing, captions, title, thumbnail and hashtags in Chrome. Tags are plain text and may need selection in the portal. Publish or save a draft yourself. Only press Enter in Terminal when finished, as this closes the dedicated browser.
5. Type published or draft after confirming that result on RedNote. Press Enter to leave it pending if uncertain. No website history is imported.

### Local history and duplicate prevention

| Command | Effect |
| --- | --- |
| `./rednote inspect latest` | Read-only JSON with path, digest and status. Exit 2 blocks repeats. No browser starts. |
| `./rednote mark 8 uploaded` | Record a confirmed transfer without claiming the post was saved or published. |
| `./rednote list` | Scan nonempty MP4s directly in Videos and show filename, state and SHA-256 prefix. |
| `./rednote status` | Count local files and show states by distinct content. |
| `./rednote history` | Show discoveries and status changes in UTC, including files since removed. |
| `./rednote mark 6 ready` | Make a checked, unsent file eligible for the queue. |
| `./rednote upload` | Prepare the first ready video in filename order. |
| `./rednote mark 6 unverified` | Keep a file out of the automatic queue pending a check. |

The first nonempty scan marks existing videos unverified. Later new content becomes ready. An explicit number can select an unverified video. A renamed or copied file shares the same history. A re-encode has a different hash. Pending, uploaded, draft and published files are blocked from repeat transfer until you manually change their state.

Playwright records pending immediately before file selection. If Chrome closes, a selector changes, or an upload fails, check RedNote before retrying. Finish the post manually if possible. Use mark with published, draft or ready after checking. Closing a form may discard an unsaved draft. An upload attempt does not establish that RedNote saved it.

History lives in ~/Library/Application Support/RedNoteStudio/uploads.sqlite3 and login data in chrome-profile alongside it. Keep these private. Deleting the database loses duplicate protection. The editor's history.db tracks editing jobs separately. Never commit Videos, runtime, browser profiles or database files.

Run `/usr/bin/python3 -m unittest -v` for local tests. Include `PYTHONPATH=runtime` before the command to run the intercepted browser form test with Chrome. It uses dummy bytes and intercepts all page requests locally. The live form can change independently.

## Private posting history

The editor and the upload or mark commands create missing RedNote, TikTok and Instagram
history files in `Suivi/` beside `Videos/`. Existing files, even empty ones,
are preserved. Read-only CLI lookups do not initialize these files.
Keep platform guides in `Suivi/` and only exported videos in `Videos/`.
Both folders are ignored by Git. Update posting records after verifying the
platform status. Initialization never schedules or publishes a video.

## Instagram Reels

See the [Instagram scheduling guide](docs/instagram.md) for batch planning,
bilingual captions, duplicate checks and verification in Meta Business Suite.
Scheduling is a separate browser workflow. Track results privately in
`Suivi/Historique-Instagram.csv`.
