Fix a 32 second Blender clay stop-motion film (a caricature puppet of Will Smith eating spaghetti) from a finished review, then deliver a rough preview of the whole film for the owner to review. Do not do the final render.

Project: spaghetti. Read notes/REVIEW.md first: 24 faults, worst first, with poses, times, causes in the source and what a good result looks like. Pictures are in notes/review/, and the owner's own screenshots are notes/1.png to 5.png. Current film: out/clay-spaghetti.mp4 (12 poses a second, shots S1 to S8). Source: src/ (anim.py is the acting and shot timing, stage.py the set and rig, sculpt.py the heads, noodles.py and rope.py the pasta, sound.py, post.py). src/ and tools/ are still the version 1 code; backup/v1-code is a copy. Keep that copy and the version 1 films in out/ unchanged.

The owner's words on version 1: "mouth looks weird"; "spagetti glitching through him and window etc"; about the noodle that suddenly runs from his mouth to the window, "how the fuck did this end up here? doesn't make sense"; and "improve the animation". Those come first:
- The mouth closes believably around the noodles, and no teeth show on a pursed mouth, on him or on the rack heads. The review found that teeth also flash depending on render order, so fix the cause, not single frames.
- No noodle passes through his face, body, hands, clothes, the plate, the sill, the curtains or the wall, and every noodle is one continuous piece.
- The audience understands at once, without words, how the noodle got to the window and what is at the other end.
- The acting has clear intent, varied tugs, visible eyes and good timing, and the wall drop cannot be missed.
Then the rest of the review. The film should open on him and the pasta, not on a clapperboard. You may restage, retime or replace shots if that is the better fix; keep the film at roughly its current length and the sound in sync with any new timing.

Make it good enough to impress someone who does this for a living. Keep rendering, zooming in and fixing whatever looks worst. Look at contacts at full size, never only in small tiles. Extend the contact check (notes/review/measure_v1.py is a start; it skips S3, the fork and the candle, and did not check the sill, curtain and wall in S4, S5 and S8) and run it on every pose of the new film.

He must stay an obvious, friendly handmade clay caricature in every frame, never lifelike and never an ugly racial caricature. No AI video, no voice imitation.

Known traps:
- load() in src/noodles.py can hold about 18 GB while building S5, and the review script reached 22 GB. The machine has 32 GB and 16 cores shared with other work: fix that or load in pieces, watch memory, and run everything under nice. Stop only your own processes.
- tools/pre.sh starts a paid Modal render at the end. tools/draft.sh and tools/all.sh use old shot lengths.
- Texture or sculpt changes need the generated parts rebuilt before they show.

Deliver:
- out/v2-rough.mp4: the complete film at every pose, with sound in sync, low samples, large enough to judge contacts (about 960x540).
- out/v2-rough-sheet.jpg.
- The source ready so that the final render is one command, with that command written down in notes/PROGRESS.md.
Before you report, step through the finished rough film itself at full size, every shot, and fix what you still see.

Limits: at most $0.75 of new Modal spend, read from `modal billing report --for today --json` for the app spaghetti-clay, which stands at $1.25 now (if the date has changed, count from your own starting value). Do not start other agents. If a limit gets close, finish the most visible problems first and still deliver the rough film. Keep notes/PROGRESS.md short and current, so the work can continue if you are interrupted. Publish nothing and post nothing.

Report: what you changed for each review fault (fixed, partly fixed, not fixed), the contact check result per shot, what is still weak or unchecked, including whether you checked the sound, file paths, the final render command, and the real cost and quota used.
