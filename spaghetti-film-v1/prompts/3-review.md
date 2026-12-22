Review and fix a 32 second Blender clay stop-motion film (a caricature puppet of Will Smith eating spaghetti), then deliver a rough preview of the whole film for the owner to review. Do not do the final render.

Project: spaghetti. Current film: out/clay-spaghetti.mp4 (12 poses a second, shots S1 to S8). Source: src/ (anim.py is the acting and shot timing, stage.py the set and rig, sculpt.py the heads, noodles.py and rope.py the pasta, sound.py, post.py). tools/pre.sh rebuilds the generated parts, tools/gpu.py renders on Modal, tools/draft.sh renders locally. A copy of the version 1 code is in backup/v1-code. Keep that and the version 1 films in out/ unchanged.

The owner's complaints, with screenshots in notes/:
- 1.png: the mouth looks weird. The lips are a flat slit that does not close around the noodles, with a hard line across them.
- 2.png, 3.png, 5.png: the spaghetti glitches through him, the windowsill and the curtain, and in 3.png it breaks into separate pieces at his cheek and hand. A grey patch, probably teeth, also shows inside the pursed mouth.
- 4.png: teeth sit on top of a pursed mouth on a rack head (the grin swap is half done).
- 5.png: "how did this end up here? doesn't make sense". After the eating shot, a noodle suddenly runs from his mouth to the window. Nothing shows how it got there. The audience must understand it at once without words.
- Improve the animation overall.

I also noticed: a red dot on his nose that reads as a pimple, contour-line rings on the clay, a floating bit by his eyebrow when he turns (about 18.6 s), a cropped SLURP label, and a wall drop that is easy to miss. The film should open on him and the pasta, not on a clapperboard.

First watch the film yourself shot by shot, with consecutive full-size frames, zoomed in, and write your own list of everything that is wrong, not only the points above. Then fix it all. Make it good enough to impress someone who does this for a living. Keep rendering, zooming in and fixing whatever looks worst. Small tiles hid these glitches last time, so check contacts at full size, and also check by measurement on every pose that no noodle passes through his body, hands, clothes, the sill, the curtains or the wall, and that each noodle is one continuous piece. How you fix the story and the acting is your decision.

He must stay an obvious, friendly handmade clay caricature in every frame, never lifelike and never an ugly racial caricature. No AI video, no voice imitation.

Deliver out/v2-rough.mp4: the complete film at every pose, with sound in sync, low samples, large enough to judge contacts (about 960x540), and out/v2-rough-sheet.jpg. Leave the source ready so the final render is one command, and write that command down.

Limits: at most $0.75 of new Modal spend, read from `modal billing report --for today --json` for the app spaghetti-clay, which stood at $1.25 before you started. Do not start other agents. Run local work under `nice`: the machine has 16 cores shared with others. If a limit gets close, finish the most visible problems first and still deliver the rough film. Keep notes/PROGRESS.md short and current, so the work can continue if you are interrupted. Publish nothing and post nothing.

Report: what you found, what you changed, the result of the measured contact check, what is still weak or unchecked, file paths, the final render command, and the real cost and quota used.
