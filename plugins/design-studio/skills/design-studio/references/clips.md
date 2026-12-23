# Clips from a long video, and cleaning up raw footage

Use this when the user gives a long recording (a podcast, talk, class, interview, stream) and wants short clips, or one raw clip that needs its pauses and "um" taken out before editing. You choose the clips by reading. `scripts/clips.py` does the listening, cutting and framing. Everything stays on the user's computer.

Several clips that belong to one film are another job: `story.md`.

## 1. Read it

`python scripts/clips.py read VIDEO`

- Only a part asked for: add `--from 20:00 --to 30:00`.
- Urdu, Hindi or mixed speech: add `--lang ur` or `--lang hi`, and `--model medium` (slower, far better; the first use downloads 1.5 GB, so ask once).
- Over ten minutes of video: run it in the background and tell the user it is running. If it is stopped, the same command carries on where it was. Do not start a second heavy job (cutout, render, another read) beside it.

It writes `VIDEO_clips/transcript.txt`, one numbered sentence per line:

`s41 0:13:32.4-0:13:38.0 So I handed in my notice the same day.  [pause 1.4; louder]`

The notes only point at places to look. "Louder" is not "better".

## 2. Choose

Read the whole transcript in parts of about 300 lines. Do not judge from the first part alone: strong moments are often in the middle of an answer. Keep a list of candidates as you read, then compare them.

A clip works alone when:
- **The first 2 seconds hold someone**: a claim, a number, a question, a confession, a mistake. Not "so, yeah, as I was saying".
- **It is one complete thought**, with its ending. It does not stop before the point.
- **It pays off**: the viewer learns, laughs or feels something.
- **Nothing is missing.** "He", "that thing", "like I said" must be clear inside the clip. If not, start earlier or leave it.
- It is 20-60 seconds, unless the user says otherwise. A great 15 seconds beats a padded 40.

What the user may say:

| They say | You do |
| --- | --- |
| "Give me 5 clips" | Exactly 5, the best ones, best first. If only 3 are good, say so and give 3 |
| "From minute 20 to 30" | Read and choose only there |
| "The part about X" | Find every place X comes up, also in other words. Take the best one, mention the others |
| "Suggest some", or nothing about how many | Show 3-6 suggestions and let them pick |
| "Just do it" | Choose and carry on without asking |

Suggestions are a short table: title, where in the video, length, why it works. Titles in the user's language. No scores and no promise that it will go viral.

**Starting with the strongest line** (then going back to the beginning) is allowed when it is a real line from the same thought. Never join sentences so that someone seems to say something they did not mean, and never cut away a "not", an "if" or the other half of an opinion. Read the joined text once as a stranger would. If it now means something else, do not do it.

## 3. Cut

Write `picks.json`. Sentence numbers are safest:

```json
[{"name": "Why he quit", "why": "opens on the decision, ends on the result",
  "parts": ["s52", "s41-s51"]}]
```

`python scripts/clips.py cut VIDEO --picks picks.json`

A part can also be times: `["13:32", "14:10"]`. The clip comes out vertical, 1080x1920, following the person. `--shape square` or `--shape original` for others. Words are not cut into; pauses over 0.45 s are shortened (`--max-pause 0.8` for a slower, serious talk), and a clear "um" is removed. Words like "matlab", "like" or "you know" stay unless the user wants them gone: `--fillers "matlab,you know"`.

Then check each clip: make a contact sheet and look at it, and read its text in `clips.json`.
- A line marked `CHECK` needs a look. With two people in the picture, the script cannot know who is speaking: set `"focus": 0.3` (0 is left, 1 is right) for that pick, or split it into picks per speaker, or use `--shape original`.
- A pause that carries feeling (before a hard answer, after a joke) should stay: use a larger `--max-pause`.

## One raw clip

`python scripts/clips.py tidy raw.mp4 --out clip.mp4`

It takes out silences and "um", and prints lines that seem to be said twice. Read them, keep the better take (usually the last), and run it again with `--drop s3,s7`. It works the second time from what it already heard, so it is quick. Rambling and side remarks are yours to find in the transcript; drop them the same way.

## 4. Hand over to the editor

Every clip has `NAME.words.json` beside it with the words timed to the new clip, so do not transcribe it again. Read it, and correct names and mixed-language words before they go on screen. Then edit each clip as in `video.md`. Several clips from one video share one look, so they read as a series, but each gets its own opening. Finish and show one clip first; do the rest after the user likes it, unless they asked for all of them straight away.
