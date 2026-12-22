# Hagia Sophia, a 60 second film made by Claude Opus 5.6 in Blender

[![Frames from the film](film-sheet.jpg)](https://github.com/ytkimirti/ai-demos/releases/download/hagia-film-v1/hagia-film.mp4)

**[Watch the film](https://github.com/ytkimirti/ai-demos/releases/download/hagia-film-v1/hagia-film.mp4)** (1080p, 24 fps, 59.6 seconds, with sound, 203 MB) or the [smaller copy](https://github.com/ytkimirti/ai-demos/releases/download/hagia-film-v1/hagia-film-web.mp4) (82 MB).

When GPT-6.3 Astra came out, films it made in Blender went viral on X. I wanted to try the same with Claude Opus 5.6. It was not as impressive as I thought it would be, but here is everything: the code, the prompts, the costs and what went wrong.

- No AI video and no AI images. Opus wrote Python, and Blender's Cycles rendered it.
- 13 shots, 1,430 frames.
- The mosaic is 56,880 separate stones, placed and coloured from a public domain photo.
- Every date on screen has two sources, see [film/FACTS.md](film/FACTS.md). Clothes, weather and exactly how the dome broke are guesses.
- Free assets are listed with their licences in [film/CREDITS.md](film/CREDITS.md).

## The story

| Shot | When | What happens |
|---|---|---|
| `eyeA` | | A chisel uncovers an eye under plaster |
| `fireA`, `fireB` | January 532 | The old church burns in the Nika riots |
| `build` | 532 to 537 | The new church goes up |
| `quake`, `fallIn`, `fallOut` | 7 May 558 | The dome falls |
| `after` | | One person stands under the open ring |
| `nave` | 24 December 562 | Sunrise under the rebuilt dome |
| `ott`, `dome` | After 1453 | A mosque with minarets, gulls over the dome |
| `eyeB` | 1930s | The whole mosaic face comes out from under the plaster |
| `sunset` | | The sun sets behind the dome in late December |

## My prompts

These are my own messages, typos included. I left out the parts that were only about accounts and setup. I talked to one Claude Code session, which wrote the longer prompts in [`prompts/`](prompts) and gave the work to subagents.

1. The start:
   > I want you to analyze now that the new Opus model came out. I want you to analyze what people shared as like agent demos and that were impressive in Twitter when the new Astra model came out that became popular like 3D demos or not games but like 3D video demos and stuff like that. So I want you to find ideas like that for me that can go viral in Twitter and we are gonna make some videos with you and we are trying to we will try to go viral in Twitter with the same formula.
2. > do one with hagia sophia, and sagrada familia, make it AS MUCH impressive as possible please, run as subagents, and find more ideas for me please, we can even make the "same" thing tbh no issues
3. After the first full preview:
   > The mosque's geometry looks wrong to me to be honest, and outside is not detailed at all and the rest of istanbul is not detailed too, and no birds bro, more birds, fire looks so unrealistic too, fix all
4. After it was fixed:
   > ok analyze all of the run, what went wrong? or why it consumed that much money? can we make more efficient? or better? what were the issues? also this was not as impresssive as I thouthg, that i saw from the other demos etc
5. On the new plan:
   > you can download stuff from internet SFX models textures etc etc all good
6. > also i like the closeup etc stuff, but I wanna give freedom to the agent, so not restrict it, just saying "closeups" details etc is enough in the prompt i think
7. After seeing the three finished shots:
   > Go

The longer prompts that Claude wrote for its subagents, in order. File paths were shortened for this repo.

| File | For |
|---|---|
| [1-first-brief.md](prompts/1-first-brief.md) | The first version, with the "everything from code" rule |
| [2-round-2.md](prompts/2-round-2.md) | Two agents, one for the interior and one for the exterior |
| [3-round-4.md](prompts/3-round-4.md) | Three agents for the building, the city, and the fire and birds |
| [4-director.md](prompts/4-director.md) | The short prompt behind the final film |
| [5-finish-the-film.md](prompts/5-finish-the-film.md) | The message that turned three shots into the full film. It went over its $7 GPU limit, at $8.85 |

## What went wrong the first time

The first version was one long 68 second camera move. I never rendered it in full HD. The [small preview](https://github.com/ytkimirti/ai-demos/releases/download/hagia-film-v1/first-attempt-preview.mp4) is there if you want to compare.

- **A rule nobody asked for.** Claude decided that everything had to come from code, with no downloaded textures or models. That held it back.
- **No close-ups, no cuts, almost no change of light.** The films that went viral cut every few seconds and put stone, ropes and people right in front of the camera.
- **The building was checked against photos too late.** The shape was wrong until I complained, then it was rebuilt with cameras matched to real photos.
- **Many agents with long prompts** made the parts, and nobody was directing the whole film.

What helped: a much shorter prompt, one agent as the director, free assets allowed, close-ups and cuts, and a stop after three finished shots so I could look before spending more. The final film still reuses the building, city, fire and birds from the first version.

## What is still wrong

- Some people near the fire look like wooden dolls, and some window flames have hard, straight edges.
- Some rubble floats in the air in the shot under the open dome, and holes open in the pile.
- The hand with the chisel wears a modern looking ring.
- The lamp ring swings faster than something that heavy would.

## What it cost

Rendering ran on rented L40S GPUs at Modal. It used **$22.36** in total, all from the $30 free credit.

| Part | Cost |
|---|---|
| First version: tests, simulations and previews | $11.69 |
| Final film: tests, cloth simulation, three first shots and the full render | $10.67 |

Most full HD frames took 2 to 15 seconds each. The logs are in [film/GPU-LOG.md](film/GPU-LOG.md) and [first-attempt/GPU-LOG.md](first-attempt/GPU-LOG.md). Their own dollar numbers are estimates and too low, the table above is from Modal's billing report.

## The code

| Folder | What is inside |
|---|---|
| [`film/`](film) | The final film. `src/shots.py` has most shots, `eye.py` the mosaic, `nave.py` the sunrise, `sunset.py` the sunset, `people.py` the crowd, `sound.py` the sound, `post.py` the colour, captions and cut. `src/old/` is the building, city, fire and birds from the first version. Files ending in `1.py` made the first three shots |
| [`first-attempt/`](first-attempt) | The first version, unchanged apart from file paths |
| [`prompts/`](prompts) | The prompts above |

This is the code as the agent left it. It is dense, it was written to be run once, and I have not tested a rebuild from a clean copy of this repo. Roughly:

1. You need Blender 5.3.1, ffmpeg, a [Modal](https://modal.com) account, and Python with `modal numpy scipy opencv-python pillow scikit-image soundfile`.
2. Unpack [`assets.zip`](https://github.com/ytkimirti/ai-demos/releases/download/hagia-film-v1/assets.zip) inside `film/`. It has the people, motion capture, sounds and plaster.
3. Bake the fire and smoke with `first-attempt/tools/modal_bake.py`. The result is about 1.6 GB and stays in a Modal volume called `hagia-cache`. Copy it back with `modal volume get` into `first-attempt/cache`, and link that folder as `film/src/cache`.
4. Build the scenes with Blender from the scripts in `film/src/`, then render every shot with `film/tools/all.sh` and `film/tools/full.sh`.
5. Run `python src/sound.py`, then `python src/post.py out/hagia-film.mp4` from `film/`.

## Licence

The code is under the [MIT licence](../LICENSE). The font, sounds, people models, plaster scan and mosaic photo keep their own licences, see [film/CREDITS.md](film/CREDITS.md).
