# RedNote Studio

Run **Automatic.command** once from this folder on macOS. This registers a per-user LaunchAgent named local.webmirror.rednotestudio at login. Allow Documents and Downloads access if macOS asks. No browser, ChatGPT or WebMirror process needs to remain open for editing. Use **Stop.command** between jobs to unregister. Re-run Automatic after moving this folder.

- Input is ~/Downloads/Bubblegum Videos/. Set that location in Bubblegum. The first run skips existing clips. Only new bubblegum-*.webm recordings and complete five-file session folders are considered. Files must be stable across two polls.
- **Manual.command** accepts a dragged file or session folder. It retries failed edits. The same source will not be exported twice while its recorded output exists.
- Output is Videos/vid-00001.mp4 and up. Only final 1080 × 1920 MP4s are published. Do not put these in Git. Originals are never modified. No upload or social posting.
- Logs, temporary processing, the compiled helper and SQLite history reside under ~/Library/Application Support/RedNoteStudio/. If no file appears check studio.log for missing permissions, dependencies or an unsupported lesson. Logs can contain recognized text.
- Requires /usr/bin/python3 with Pillow, NumPy and SciPy, Swift command line tools, FFmpeg, Tesseract and whisper-cli with ~/.cache/openwhispr/whisper-models/ggml-base.bin. The bundled chi_sim.traineddata is from https://github.com/tesseract-ocr/tessdata_fast under Apache 2.0 (LICENSE-tessdata).

Optimized for the portrait Duolingo repeat-after-me layout. Prefer separate tracks and a full-height phone. Legacy mode expects the 2940 × 1912 centered view, warm foreground and lower-right camera used in the dinner recording. Other layouts, lighting, exercises or languages may require manual editing. The editor uses visible Mandarin prompts as practice captions. Pinyin is machine-generated. It is not a pronunciation assessment. Face landmarks or motion are approximate reaction cues. Review the export before posting.
