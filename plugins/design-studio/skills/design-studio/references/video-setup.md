# Video tools: set up once on Windows

0. `python --version` and `node --version`. If Python is missing, or only a Microsoft Store message appears, try `py`; if that works, write `py` for `python` everywhere. Otherwise ask, then `winget install --id Python.Python.3.13 -e` and `winget install --id OpenJS.NodeJS.LTS -e`, and reopen Claude.
1. FFmpeg: `winget install --id Gyan.FFmpeg -e`, then close and reopen Claude Code. HyperFrames ignores an FFmpeg kept inside the project; if it sits elsewhere, set `HYPERFRAMES_FFMPEG_PATH` and `HYPERFRAMES_FFPROBE_PATH` to the two .exe files.
2. `python -m pip install faster-whisper onnxruntime opencv-python numpy imageio-ffmpeg fonttools pillow`.
3. `npx hyperframes doctor` shows what is missing. If its own browser will not download, set `HYPERFRAMES_BROWSER_PATH` to the installed Chrome or Edge.
4. Its Whisper `transcribe` needs build tools on Windows and by default turns other languages into English, and its `remove-background` can hang while installing. Use `scripts/words.py` and `scripts/cutout.py` instead.

The first video needs internet: person finders (270 MB), speech model, fonts, and HyperFrames with its browser. Say so once. Later films need none.

**Where to work:** `%USERPROFILE%\Videos\Design Studio\JOB\`, not Desktop or Documents when OneDrive copies them. Copy the raw clips there and leave the originals alone; put only the finished film where the user wants it. Put every path in quotes.

## Keep it free and private
- Run `npx hyperframes telemetry disable` once, and set `HYPERFRAMES_NO_TELEMETRY=1`. Skip the "usage note" and the `usage --json` step its skills ask for.
- Free and local: cutouts, captions, effects, grading, rendering. These upload or need an account, so never run them without asking: `share`, `publish`, `cloud`, `auto`, `reverse`, `templates`, `transcribe --engine heygen`, `snapshot --describe`, its music catalogue and avatars. Office footage stays on the computer.
- Run one heavy job at a time (cutout, transcript, render). Render the full film once, at the end; until then use single-frame snapshots.
