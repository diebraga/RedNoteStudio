# RedNote Studio

## Mandarin series titles

Start every proposed or published title with `Day N | 中文标题`. For Instagram and TikTok use that same first line. Write the description in Chinese, refer to the actual clip, and end the prose with a question about pronunciation before relevant hashtags.

The assistant determines N from the private RedNote history in Suivi, including daily logs. Reuse the assigned day for the entire batch, retries and cross-posts. For a new batch use the last confirmed published series day plus one. Check ambiguous or scheduled entries against Creator before assigning a new day. Never count clips or calendar gaps. Supply --day automatically when preparing an upload. Record the day with the filename in the private posting history. This convention does not authorize posting.


Editing ends at the local MP4. Never open Creator Center, send a file or queue an upload as a side effect of editing, exporting or scanning. Wait for a separate, explicit upload request identifying the video. Upload does not authorize publication, scheduling, saving a draft, or editing metadata.

For every export, including custom edits, use naming.next_export(output_folder, original_source) for vid-NNNNN-YYYY-MM-DD.mp4. Use the original recording for the date, even for multiple cuts from one recording.

## On an explicit request to upload

1. Run ./rednote inspect latest (or the requested number). Use the single path returned. Stop on errors or exit 2. Never substitute another file. For unverified older material check possible duplicates before sending.
2. Use the existing signed-in Google Chrome tab at https://creator.rednote.com/publish/publish?from=menu&target=video via the computer-use tool. Do not start Playwright or a new profile. Confirm the account and empty video form. Never overwrite an existing upload.
3. Click 上传视频. In the macOS Open sheet use Cmd+Shift+G, select all, type the absolute path with typeText. Wait for the matching path result before Return. Verify the selected file URL and enabled Open button before clicking once.
4. Read only the RedNote portion of the accessibility tree. Filter to filename, 上传中, 重新上传, 检测为高清视频 and error messages. Match filename and completion indicators. Never resubmit on a timeout. Keep the form open for review.
5. Record ./rednote mark FILENAME uploaded --sha256 HASH after confirmation or pending for an uncertain transfer. Use the exact name and hash from step 1. If history is unwritable, report it. Never mark published from upload success.

Minimize output. Reuse the app handle and fresh element IDs, batch deterministic actions and check the resulting state. Avoid screenshots, unrelated tabs, full page dumps and repeat login checks.

For platform-specific requests, consult Suivi/RedNote.md or Suivi/TikTok.md and the matching local history if available. Keep private records in Suivi, never in Videos. Only record confirmed states. Never infer permission to publish from editing.

For explicit Instagram scheduling requests, follow docs/instagram.md. Check Suivi/Historique-Instagram.csv and Meta before uploading. Keep Instagram scheduling separate from editing and other platforms.
