# Hagia Sophia, round 2 (two agents in parallel)

Read `1-first-brief.md` first (bar and rules; its Machine and Checkpoint sections are replaced by this file), then `SHOTS.md`, `FACTS.md`, `out/hero_sheet.jpg`, `out/contact_sheet.jpg`, `src/`.

The user wants it as impressive as possible, and asked for high quality reference photos so that the detail gets much richer.

## Reference photos
- Folder `ref/photos/`. `refsearch.py` (run from that folder) searches Wikimedia Commons for photos over 2500 px and writes `candidates.json`; Commons returns 429 if you go fast, so one request at a time. Commons only serves certain thumbnail widths.
- Pick about 8 to 12 excellent ones for your half. Keep source and licence in `ref/photos/SOURCES.md` (append).
- To save tokens, view a contact sheet, then crops at about 1000 px of what matters. Write what you measured or saw as short numbers and facts in `ref/NOTES-<part>.md`, and model from that.
- Photos are for looking only. No photo, crop, traced texture or sampled image may enter the film. All textures stay procedural.

## GPU: Modal only. No RunPod.
- `modal run tools/modal_render.py --frames 36,1100 --out out/gpu/x --res 1920x1080 --spp 96 --per 1 [--dev CUDA]`. Written but not yet proven: a first test of frame 36 was running at 03:21 (Turkey time). The exterior agent owns this script: make it work, try OPTIX first, then CUDA. The interior agent waits for a line in `GPU-LOG.md` saying it works and uses CPU stills until then.
- Money: L40S costs about $2 per hour, billed per second, and there is $30 of free credit per month that must also cover the final render (about $15). So at most $3 each this round. After every run append frames, seconds and estimated dollars to `GPU-LOG.md`. Check with `modal billing summary`.
- Be frugal: judge at 960x540 with 48 samples, a few frames per run, several frames per container (`--per`) since scene build is paid too. 1080p only for a last look. Never leave an app running: check `modal app list` at the end.
- One local blender per agent, 4 threads, `nice -n 15`.

## Who owns what
- **Interior agent**: frames 870 to 1410 (drop through the ring, dome closing, the look up, turn, tilt west, exit through the door). First move interior code out of `hagia.py` into `src/interior.py`, and interior materials into `src/interior_mats.py`. The gold is flat orange paint and the light beams are hard white bars: this must become the best moment of the film. Real things to get right: gold tesserae tilted individually so they glitter as the camera moves, ribs and 40 windows with bright halos, seraphim on pendentives (stylised, from code), book-matched marble slabs, deep-cut lace capitals and monograms, green and porphyry columns, galleries, cornices, marble floor with reflections, hanging lamps, soft dusty shafts, tiny people for scale. Light mostly cool daylight against warm gold, not orange everywhere. Match the era: 562 has no Ottoman roundels and mostly non-figurative mosaics, check FACTS and sources.
- **Exterior agent**: everything else, plus `modal_render.py`, `render.py`, `titles.py`, `film.py` camera. In order: (1) 558 collapse, now loose boxes and dark: big curved shell fragments with brick thickness, broken edges, brick debris, billowing dust, readable fall; (2) 1453 to 1577: the camera spends about a second on bare ground and roofs, people look like pawns, minarets and buttresses look like white untextured models with floating parts; (3) the ending: the building is too small from 57 to 64 s, end closer and bigger; (4) surfaces: plaster stains, brick and mortar bands, lead sheets with seams, weeds, ground, less repeated houses.
- Shared files (`lib.py`, `fx.py`, `hagia.py`, `film.py`): small edits only, re-read right before editing, and never leave them broken. If you need a camera change in the other half, ask the other agent through SendMessage if you can, else note it in your report.

## Accuracy (exterior agent)
Labels need two sources. Sources disagree on the first two minarets and 1577 is inferred: use a wording that is true without a wrong exact year. 1616 and 1935 have no source in FACTS.md. "Blue Mosque" must not appear before 1609. The film ends in 2024.

## Method and stop
Fix three frames of your half as your test set and re-render the same ones each round. After each round, compare with the photos and list the three things that most give it away as a render, then fix the biggest. Work in few, large edits: every step costs quota.

Stop at **0.75pp** each on `budget self --scope actor`. The meter lags by about 0.2pp, so start wrapping up at 0.5pp. Leave the film building and rendering cleanly. No full-film render.

Report in under 200 words: contact sheet path (before and after of your test frames), what is still weakest, measured GPU seconds per 1080p frame, dollars, pp. Be honest about what looks bad.
