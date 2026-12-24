# The story: script, order, and several clips into one film

Read this before cutting anything where someone talks for more than 10 seconds, and always when there are several raw clips. Editing cannot save a story in the wrong order. Order first, shots second.

## Several raw clips, one film

`python scripts/story.py read FOLDER` hears every clip and writes `FOLDER/story/lines.txt`: every sentence with a number (A1, A2 ... B1 ...), what was said twice, and `pictures.jpg`. Then:

1. **Read every line of every clip** and look at the pictures. The files' order is only the order of filming. The best opening is often in the last clip.
2. **Write one sentence first**: who wants what, and what is in the way. If you cannot, the film has two subjects: choose one and tell the user what you left out.
3. **Write `story.json`** (format: `python scripts/story.py -h`) with the beats below.
4. **`story.py check FOLDER/story`** prints the script as the viewer will hear it, with times and weak places. Read it aloud in your head as a stranger. Change and check again until nothing sags. It costs nothing, so do it several times.
5. If they are there to choose, show the script and two other first lines before you edit. If they said "just do it", go on.
6. **`story.py join FOLDER/story --out clip.mp4`** cuts and joins: one size, one loudness, close colours, pauses tightened. It also writes the words and where the pieces meet. The person is cut out in the background from this moment, so write the plan at once.
7. **Edit** `clip.mp4` as usual (`video.md`). Begin a new shot at every place where pieces meet, or cover it with a full-screen shot; `edit.py` warns where you forgot. A jump between two clips of one person in the same seat looks best covered by a different framing or a new world.

**One seamless film.** Where two pieces meet, plan what covers the jump while you write the plan: a full-screen scene, or a new shot with a move of the whole picture (`video.md`, Cuts of the footage itself).

Clips without speech (the place, the hands, the product) are pictures to lay over the voice: use them as `media` in a `card` shot on the word they show, not as pauses in the story.

One long clip works the same way: put it alone in a folder.

## The loop that keeps people watching

A viewer stays while they want to know something. Four beats, then again:

1. **Stakes.** Someone to care about, something they can lose or win, and a reason it is now. It does not have to be large, only close to the viewer's own life: rent, a wedding, a wasted weekend, looking foolish. No stakes: "I tried a new oven." Stakes: "The guests come at eight and the oven just died."
2. **Question.** Give just enough for one question to form in the viewer's head, and do not answer it yet. They should ask it, not you. "She has one evening. The shop is closed." (How will she do it?)
3. **Turn.** Lead them to expect one thing, then show another. The gap between the two is what they remember. "I thought I needed a better camera. I needed a window."
4. **Next question.** When you answer, open a new one in the same breath. "That fixed the light. Then I heard the sound." A short film has one loop, a strong one has two or three, each smaller and quicker than the last.

Then the **end**: close the first question last, and say one thing to do.

What makes it stronger:
- **Hook under 3 seconds**, at most 12 words: the trouble, the number, the claim, or the result before the reason. Never a greeting, "so", "today I will" or who they are.
- **Therefore or but, never "and then".** Between any two parts, one of these words must fit. If only "and then" fits, one part can go.
- **Plant and return.** Show or name something early that has a meaning only later: an object, a number, a card turned face down. The film feels finished when it comes back.
- **The end is made of things already seen.** List everything the last scene needs; each must have appeared earlier for another reason, best inside a joke or a side detail.
- **Show the danger or the surprise through something else first**: a shadow, a reflection, a gap, a sound. And let the viewer know a little more than the person in the film.
- **Words never name what the picture shows.** One of the strongest films has 19 words, none about the person it is about.
- **Quick, quick, quick, then stay.** The longest shot sits on the feeling and is several times longer than the others. Silence belongs on the joke or the turn.
- **Make the open question visible.** A list with one line still empty, a progress line with a flag marked "?", a covered number. The eye sees that something is still to come. Works very well in lists of steps.
- **Tell them which part matters**: "the third one is the one people miss" holds better than "three tips". It must be true.
- **One example instead of three claims**, with a name, a day or an amount they really said.
- **Say it once.** A second way of saying the same thing goes, even a pretty one. Keep the shorter.
- **Turn every 20 seconds at the most**, in short films every 8 to 12.

- **Start from a life, not from a list.** The best material is a thing someone lived, with its odd details. Your part is order, gaps and a new angle on it. Do not hand out "viral ideas", and do not rebuild somebody else's film with another face in it.

## Which beats for which film

| Film | Order |
|---|---|
| Story about a person | hook (the worst moment) → stakes → question → turn → answer → end |
| Ad | hook (the trouble) → proof it is real → the thing → what changes → offer → one thing to do |
| How-to, list | hook (the result) → what goes wrong without it → step, step → "the one people miss" → end |
| Opinion | hook (the claim) → what everybody thinks → why not → one example → what to do instead |
| Before and after | after, half a second → before → what was in the way → how → after, full |
| Place, food, clothes | the most beautiful second → who it is for → three details, near then far → where and how |
| Day, wedding, event | a face with a feeling → where we are → waiting → the moment → quiet ending |

No turn in a small ad is fine. An invented one is not.

## Choosing between lines

- Same line twice: keep the one with life in it, not the one with fewer mistakes.
- Keep the short breath before something hard to say. Cut all others.
- A sentence that begins with "he", "that" or "but" after a jump: is it clear who or what? If not, take the line before it too, or leave it.
- **A wrong or missing line:** look for it in the other files before giving up. The first words of one take and the rest of another make one good sentence, if the join falls in a breath. Tell the user which words of the script were never said.
- A sentence may run on from the end of one file into the next. Join the two halves in order, and read the text that `join` prints: it is exactly what is heard. A scrap of a word there means the part is one word too long.
- Cut inside a sentence only at a real pause. Half sentences must sound finished.
- 30 to 45 seconds for most reels. Longer only while questions keep opening. If the raw material holds 20 good seconds, the film is 20 seconds.
- What is missing: say it in one line ("nobody says the price; can you record one sentence?"). Offer the exact words. Text on screen may carry a fact they gave you, never one you made up.

## Honest

Real order may change, meaning may not. Never join half sentences into something the person did not say, never drop a "not" or an "if", never move a reaction to another question. Do not invent stakes, numbers, customers or endings. A strong structure keeps attention; nothing makes a video impossible to skip, so promise no views.

## A new script, before filming

When nothing is filmed yet, `studio-script` writes it. Use the loop above for the order, write ten first lines and keep the one that makes you argue back, and mark next to each line what will be on screen. Lines are for the mouth: under 14 words, no words the person never uses. Ask them to film each beat as its own clip, twice, with one second of quiet before and after, and 5 clips of hands, place and things without speech.
