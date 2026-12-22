# Film brief: one building, all of its history, one film

Two films are made in parallel by two agents: `hagia-sophia/` and `sagrada-familia/`. Work only in your own folder.

## Goal
A 60 to 75 second film for X, made with Claude Opus 5.6 driving Blender from Python, that makes a stranger stop scrolling and say "this was code?". The user asked for it to be AS IMPRESSIVE AS POSSIBLE. Quality beats speed.

The bar: `research/reference-sagrada-frames.jpg` (24 frames of a GPT-6.3 Astra film, 1.1M views; video next to it, 640x360 copy). Beat it on realism, detail and emotion. Same format is fine. Design your own shots, do not copy its shots one by one.

What the hit posts share (from 1,958 posts):
- The first second is already the strongest or strangest image. No title card, no fade from black.
- A year counter gives a reason to keep watching. Something breaks, burns or falls.
- Real places, so viewers judge the accuracy themselves. Historical errors get punished in replies.

## What makes it look real
- Light first: low sun, long shadows, Nishita/multiple-scattering sky, aerial haze with real depth, volumetrics where they earn it. Change time of day and weather between eras.
- Detail at three scales: silhouette, mid-size parts (cornices, buttresses, scaffolds, windows), surface (stone courses, chipped edges, stains, roughness variation). Bevel edges. Break up repetition.
- Life and scale cues: people, carts, birds, smoke, dust, boats, trees, washing lines, cranes. Instance heavily.
- A city around it that belongs to the era and grows, never an empty plane.
- Camera like a real drone or crane: slow, weighted, with parallax from foreground objects. Physically plausible lens, light depth of field, motion blur.
- Construction should be animated: blocks, scaffolding and centering arriving, not a crossfade between models.
- Grade: filmic (AgX), restrained, slight grain and halation. Avoid the grey-brown fog look and avoid orange everywhere.
- Typography: small, one good typeface, year counter plus at most a three-word label. Safe margins, readable on a phone.

## Rules
- Everything in the picture comes from code: no downloaded models, textures, HDRIs, footage, and no image or video models. We will say so publicly, so it must be true. Fonts with an open licence are fine; note the licence.
- Research real plans, dimensions and dates first (web search, curl). Use at least two sources for each date shown on screen. Save facts and URLs in `FACTS.md`. Look at reference photos for proportions; never put them in the film.
- No people recognisable as real individuals.
- Never use em dashes or a middle dot in any text.
- Never put private details (names, emails, projects) in web requests.
- Never print secrets or read credential files.

## Machine
- `blender` (5.3.1) is on PATH, headless: `nice -n 15 blender -b ...`. This dev server has 16 cores and 31 GB RAM shared with many agents, and no GPU. Use Cycles with `threads=4`, at most ONE blender process at a time, under 8 GB RAM. EEVEE will not work well here.
- A 640x360 frame of a trivial scene took 14 s at 32 samples, so preview with stills and very low resolution animatics. Do not render the full film here.
- The final render will run on a rented GPU (Cycles OptiX) that only the coordinator can start. Do not rent anything. Aim for 1920x1080, 30 fps, and under 10 s per frame on an RTX 4090, VRAM under 20 GB. The scene must build from scripts with one command and render any frame range independently (`render.py -- --start N --end M --out DIR`), so frames can be split across machines. No simulation that needs a previous frame unless it is baked to disk.
- Run long jobs in the background. Stop only processes you started, by PID. No pkill or killall.
- Keep your folder under 3 GB.

## How to work
1. FACTS.md and a shot list with timings (`SHOTS.md`).
2. Block out the whole film with simple shapes. Render an animatic (320x180, few samples, every 6th frame or so) and check camera and rhythm before any detail.
3. Build detail in order of screen time. Render hero stills at 960x540, LOOK at them with the Read tool, list the three weakest things, fix, repeat. Judge them against the reference sheet as a harsh VFX supervisor would.
4. View contact sheets rather than many single images, to save tokens.

## Checkpoint 1: stop here and report
Stop when you have the animatic plus 6 hero stills at 960x540 that you would show to a stranger, or when `budget self --scope actor` shows about 0.33pp of claude.7d, whichever comes first. Check the budget regularly. The coordinator will then look, give notes and send you on to the finish and the sound.

Report back, briefly: paths of the animatic, the stills and a contact sheet; the shot list in one line per shot; what is weakest; estimated GPU seconds per frame and how you got that number; pp used. Report honestly: if something looks bad, say so.
