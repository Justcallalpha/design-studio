# Design Studio

A design partner that lives inside Claude Code. Ask in plain words for a website, app screen, poster, logo, slides, video edit or animation. For new sites and apps it asks a few short questions, shows you four working options, then builds and checks the one you choose.

## Install (Windows)

1. On this page, choose **Code**, then **Download ZIP**. Open the ZIP and choose **Extract all**.
2. Right-click **Install Design Studio.ps1** and choose **Run with PowerShell**.
3. Answer Y or N when it offers to install something that is missing.
4. Close Claude completely and open it again.

It backs up your Claude settings before changing them.

## Start

1. Close Claude completely and open it again.
2. Open **Code** in Claude and choose a folder for your work. For a video, put the file in that folder first.
3. Say what you want in plain words. No commands are needed. A small poster is a good first try.

You need Windows and a Claude plan that includes Claude Code. Examples:

- "Make me a poster for my exhibition"
- "Make me a website for a small bakery"
- "This looks like AI made it. Fix it."
- "Edit this video into a 20 second reel"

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
| [gsap-skills](https://github.com/greensock/gsap-skills) | GreenSock | MIT |
| [unslop](https://github.com/heydamir/unslop) | Damir Sokolovsky | CC BY 4.0 |
| [hyperframes](https://github.com/heygen-com/hyperframes) | HeyGen | Apache 2.0 |
| [hallmark](https://github.com/Nutlope/hallmark) | Nutlope | MIT |
| [web-perf](https://github.com/cloudflare/skills) | Cloudflare | Apache 2.0 |
| [cinetic](https://github.com/Leonxlnx/cinetic) | Leonxlnx | MIT |
| [reanimate](https://github.com/NiazMorshed2007/reanimate) | Niaz Morshed | MIT |
| [video-agent-skills](https://github.com/Melvynx/video-agent-skills) | Melvyn Malherbe | MIT |

The 100 interface sounds in `assets/sfx` are by [Kenney](https://kenney.nl), public domain (CC0). Film sounds are made by [Earshot](https://github.com/Leonxlnx/earshot) (MIT), which is installed separately. The face finder in `assets/face` is [YuNet](https://github.com/opencv/opencv_zoo) by Shiqi Yu (MIT).
