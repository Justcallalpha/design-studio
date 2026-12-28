# Design Studio

A design partner that lives inside Claude Code. Ask in plain words for a website, poster, logo, social post, slides, floor plan or video edit. For every new piece of work it first asks a few short questions made for that kind of work, each with its own suggestion, and then shows you small options. You choose or mix them, then it builds and checks the one you want.

## Install (Windows)

1. On this page, choose **Code**, then **Download ZIP**. Open the ZIP and choose **Extract all**.
2. Right-click **Install Design Studio.ps1** and choose **Run with PowerShell**.
3. Answer Y or N when it offers to install something that is missing. The helpers for videos and floor plans are about 200 MB; Git, Node, Python and FFmpeg come on top if you do not have them. The first video also downloads a speech model once. Then it offers four free extras, each with its own Y or N: a computer voice, voice separation, Blender and Bun.
4. Close Claude completely and open it again.

It backs up your Claude settings before changing them.

## Start

1. Close Claude completely and open it again.
2. Open **Code** in Claude and choose a folder for your work. For a video, put the file in that folder first.
3. Say what you want in plain words. No commands are needed. A small poster is a good first try.

You need Windows and a Claude plan that includes Claude Code.

### Ten requests to copy

Change the words to fit your work. Put photos, videos and briefs in the folder first.

1. "Make an A3 poster for my print exhibition. Title: Second Skin. 14 to 20 March."
2. "Make a website for a small bakery called Saffron. Show me options first."
3. "Design a logo for Saffron, a home bakery. Warm, a little playful, no cupcakes."
4. "Make an Instagram carousel, 5 slides, about how I dye fabric with onion skins."
5. "This looks like AI made it. Fix it." (with a screenshot or the file)
6. "Edit this video into a 30 second reel with captions." (put the video in the folder)
7. "Make slides for my presentation about Bauhaus, 8 minutes, with sources."
8. "Draw this floor plan for AutoCAD." (with a photo of your sketch and the sizes)
9. "Turn my four projects into a portfolio website."
10. "Make these screens in Figma." (Figma must be connected in Claude first)

### Things you can say at any time

- "Go back to the old one"
- "Mix the type of 2 with the colours of 4"
- "Never use that again" or "I love this". It remembers your taste, colours and fonts for next time, in the file `.design-studio\me.md` in your user folder. You can read, change or delete it.
- "Just do it", when you want no questions and no options
- "Be harsh. What is weak here?"
- "Make a video from this script": it shows you three to five of 34 ready film designs with your own words in them, and you choose.
- "Cinema Mode": whole animated scenes or films in one of 630 styles. It is slow, so it stays off until you say "Cinema Mode on"; normal video edits never use it.

### Good to know

- Posters come as PDF and PNG in screen colours (RGB). For real print colours (CMYK) it needs Adobe Illustrator on your computer.
- The computer voice speaks English only and needs the extra from the installer. Design Studio does not copy a real person's voice; record your own instead, it always sounds better.
- Floor plans open in AutoCAD, and drawing them does not need it.
- Figma needs your own Figma account, and its free plan allows only a few actions a month.
- Nothing is put online, bought or deleted without asking you.

It always replies in English, whatever language you write in.

## Updates

Updates arrive by themselves. Claude checks a few minutes after your first message, and the new version is ready the next time you open it. The installer switches this on.

To update at once, run `claude plugin update design-studio@design-studio` in a terminal, then open Claude again.

## Credits

Design Studio installs these skills from their authors' own repositories. Each belongs to its author and keeps its own licence.

| Skills | Author | Licence |
|---|---|---|
| [frontend-design](https://github.com/anthropics/skills) | Anthropic | Apache 2.0 |
| [emil](https://github.com/emilkowalski/skills) | Emil Kowalski | MIT |
| [impeccable](https://github.com/pbakaus/impeccable) | Paul Bakaus | Apache 2.0 |
| [real-sfx](https://github.com/Clipwing/skills) | Clipwing | MIT (its README) |
| [gsap-skills](https://github.com/greensock/gsap-skills) | GreenSock | MIT |
| [unslop](https://github.com/heydamir/unslop) | Damir Sokolovsky | CC BY 4.0 |
| [hyperframes](https://github.com/heygen-com/hyperframes) | HeyGen | Apache 2.0 |
| [hallmark](https://github.com/Nutlope/hallmark) | Nutlope | MIT |
| [web-perf](https://github.com/cloudflare/skills) | Cloudflare | Apache 2.0 |
| [cinetic](https://github.com/Leonxlnx/cinetic) | Leonxlnx | MIT |
| [reanimate](https://github.com/NiazMorshed2007/reanimate) | Niaz Morshed | MIT |
| [reverse-engineer-reel](https://github.com/Hammad4-art/reverse-engineer-reel) | Hammad Mahmood | MIT |
| [video-agent-skills](https://github.com/Melvynx/video-agent-skills) | Melvyn Malherbe | MIT |
| [adobe-illustrator-scripting](https://github.com/github/awesome-copilot) | GitHub, awesome-copilot contributors | MIT |

Product, app and logo films are made with the [Motion Design Skill](https://app.notion.com/p/Premium-Motion-Graphics-From-One-Sentence-416b5f1fde2d819b8fe7e5ba0baade1f) by PYNK Society, included unchanged with their permission; it remains theirs. The storytelling, hook and writing guides in `design-studio/content-skills/` are [content-skills](https://github.com/artemnovitckii/content-skills) by Artem Novitckii (MIT), unchanged. The recipes for 630 film styles in `cinema-mode/styles/` come from [C++ 3D Styles](https://github.com/petergpt/cpp-3d-styles) by petergpt and contributors (MIT). The 100 interface sounds in `assets/sfx` are by [Kenney](https://kenney.nl), public domain (CC0). Film sounds are made by [Earshot](https://github.com/Leonxlnx/earshot) (MIT), which is installed separately. The optional computer voice is [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) by Kyutai (program MIT, model CC BY 4.0), with voices from VCTK (CC BY 4.0), Alba MacKenna (CC BY 4.0) and Voice-Zero (CC0). Optional voice separation is [Demucs](https://github.com/adefossez/demucs) by Alexandre Défossez (MIT). The face finder in `assets/face` is [YuNet](https://github.com/opencv/opencv_zoo) by Shiqi Yu (MIT).
