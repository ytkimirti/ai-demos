# Will Smith eating spaghetti, a clay film made by Claude Opus 5.6 in Blender

![Frames from the film](film-sheet.jpg)

A 32 second stop-motion style film, 368 poses at 12 a second, 1080p with sound.

- No AI video and no downloaded 3D models. Opus wrote Python, and Blender's Cycles rendered it.
- Opus came up with the story and the music. The sound effects are free recordings, listed in [CREDITS.md](CREDITS.md).
- GPU rendering cost $2.69 on Modal, including tests and drafts.

## The prompts

The idea of a vague prompt with a picky critic is from [@alexalbert__](https://x.com/alexalbert__). The core of it:

> Make it good enough to impress someone who does this for a living. Keep rendering it, zooming in and fixing whatever looks worst. When you think you're done, treat that as your first draft, have a fresh subagent critique it like a picky expert, then do another full pass.

One Claude Code session wrote these prompts for its subagents. File paths were shortened and Claude usage limits removed.

| File | For |
|---|---|
| [1-first-film.md](prompts/1-first-film.md) | The first complete film |
| [2-critic.md](prompts/2-critic.md) | The critic that the first agent started |
| [3-review.md](prompts/3-review.md) | A review after I said the mouth looked weird and the spaghetti went through him and the window |
| [4-fix.md](prompts/4-fix.md) | The fixes that led to the final film |

## The code

| File | What it does |
|---|---|
| `src/anim.py` | Acting, timing and camera |
| `src/stage.py` | Set, puppet and materials |
| `src/sculpt.py` | Clay heads and hands |
| `src/noodles.py`, `rope.py`, `solid.py` | Spaghetti simulation and collisions |
| `src/check.py` | Checks every pose for noodles going through things |
| `src/textures.py`, `sound.py`, `post.py` | Textures, sound, and the final grade and cut |
| `src/shoot.py`, `tools/gpu.py` | Rendering, locally or on Modal |

This is the code as the agent left it, apart from file paths. I have not tested a rebuild from a clean copy. Roughly:

1. You need Blender 5.3.1, ffmpeg, a [Modal](https://modal.com) account, and a `.venv` here with the Python packages imported in `src/` plus `modal`.
2. Add the files that are not included: Patrick Hand as `assets/font.ttf`, the GeneralUser GS soundfont as `assets/gu.sf2`, and the sounds from [CREDITS.md](CREDITS.md) as `dl/NAME.mp3`.
3. `mkdir -p lib out sound cache`, then `tools/pre.sh all` builds the textures, clay, spaghetti and sound.
4. `tools/final.sh` renders on Modal. This costs money, about $0.70 for us.

## Licence

The code is under the [MIT licence](../LICENSE). The font, soundfont and sounds keep their own licences.
