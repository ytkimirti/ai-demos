# GPU log (L40S, about $0.00056 per second)
WORKS, 03:24 Turkey time, 22 Dec: `modal run tools/modal_render.py --frames 36,1520 --per 2 --out out/gpu/x --res 960x540 --spp 48` (OPTIX is the default now: about half the time of CUDA; falls back to CUDA by itself if the driver changes).
Images land without title/grade: `.venv/bin/python src/titles.py IN OUT` adds them.

| Who | Run | GPU s | $ |
|---|---|---|---|
| exterior | probe + frames 36,1520 at 960x540, 48 spp: 7.1 s and 3.8 s per frame | 25 | 0.02 |
| exterior | OptiX workaround tests, same two frames. OPTIX 960x540x48: 4.2 s, 1.9 s. OPTIX 1080p x96: 18.5 s (fire), 7.2 s | 75 | 0.04 |
| interior | before set 6 frames 540p + round 1, 7 frames 540p (about 2 s per frame) | 43 | 0.03 |
| interior | round 2, 7 frames 540p | 24 | 0.02 |
| interior | round 3, 6 frames 540p | 23 | 0.02 |
| exterior | r1: 20 frames 960x540 x48 | 97 | 0.066 |
| interior | round 4: 5 frames 540p + frame 1185 at 1080p, 96 spp, CUDA or OPTIX as printed: 12.6 s | 41 | 0.03 |
| interior | round 5: 4 frames 1080p 96 spp OPTIX, 11 to 14 s per frame | 56 | 0.03 |
| exterior | r2: 22 frames 960x540 x48 | 103 | 0.07 |
| exterior | r3: 12 frames 960x540 x48 | 6 | 0.004 |
| exterior | r3: 12 frames 960x540 x48 | 73 | 0.05 |
| interior | motion test 1088 to 1237 at 540p 32 spp + 5 checks | 305 | 0.17 |
| exterior | r4: 8 frames 1920x1080 x64 | 190 | 0.129 |
| interior | round 7: 3 at 540p, 4 at 1080p 96 spp | 75 | 0.04 |
| exterior | r5: 4 frames 1920x1080 x64 | 218 | 0.148 |
| interior | clip 1000 to 1345 at 540p 32 spp | 660 | 0.37 |
| interior | 2 frames 1080p | 38 | 0.02 |
| interior | 2 frames 1080p | 36 | 0.02 |
| interior | final test set: 6 frames 1080p 96 spp OPTIX, 11.5 to 14.9 s, mean 12.8 s | 85 | 0.05 |
| interior | preview clip 1000 to 1345 at 540p 32 spp | 622 | 0.35 |
| exterior | r6: 4 frames 1920x1080 x64 | 5 | 0.003 |
| exterior | r6: 4 frames 1920x1080 x64 | 40 | 0.027 |
| exterior | r5, r6, profile, r7 (volume fire test 720p, 40 to 50 s per frame) | 805 | 0.55 |
| exterior | r8: 4 frames 1920x1080 x64 | 83 | 0.056 |
| exterior | anim: 59 frames 480x270 x24 | 64 | 0.044 |
| exterior | a2: 18 frames 480x270 x24 | 36 | 0.024 |
| exterior | a3: 67 frames 480x270 x20 | 79 | 0.054 |
| exterior | fin: 6 frames 1920x1080 x96 | 69 | 0.047 |
| exterior | fin2: 7 frames 1920x1080 x96 | 91 | 0.062 |
Exterior round 2 done: estimate for the full film at 1080p, 96 spp: about 9 s per frame on average (fire 13 to 28, dust 20, interior 11 to 14, the rest 3 to 6), 18,000 GPU s, about $11 to $12.
| exterior | s1: 22 frames 640x360 x32 | 13 | 0.009 |

Interior round 3 log below, $ at 1.5 times the old rate ($0.00084 per second).
| exterior | s1: 22 frames 640x360 x32 | 68 | 0.065 |
| interior | round 3 tests: 15 frames 540p, 1 at 1080p, one failed start | 90 | 0.08 |
| exterior | s2: 18 frames 640x360 x32 | 21 | 0.02 |
| interior | round 3b: 5 frames 1080p 64 spp | 65 | 0.055 |
| exterior | s2: 18 frames 640x360 x32 | 25 | 0.024 |
| exterior | s2: 18 frames 640x360 x32 | 66 | 0.063 |
| interior | round 3c: 10 frames 1080p 64 spp, one failed start | 125 | 0.105 |
| exterior | s3: 12 frames 960x540 x40 | 84 | 0.08 |
| interior | round 3 final: 8 frames 540p, 8 frames 1080p 96 spp | 130 | 0.11 |
| exterior | s4: 12 frames 960x540 x40 | 63 | 0.06 |
INTERIOR HALF IS FINAL (frames 930 to 1352, atrium content to 1600). Round 3 total about 600 GPU s, about $0.50 at the corrected rate. 1080p at 96 spp: 11.7 to 15.6 s per interior frame, 4.4 s in the atrium.
| exterior | s5: 20 frames 960x540 x40 | 63 | 0.06 |
| exterior | hd: 7 frames 1920x1080 x64 | 53 | 0.05 |
| exterior | sweep: 323 frames 256x144 x8 | 232 | 0.22 |
| exterior | fin3: 10 frames 1920x1080 x96 | 67 | 0.064 |
EXTERIOR HALF IS FINAL (frames 0 to 930 and 1355 to 2039, film is now 2040 frames). Round 3 total 755 GPU s, about $0.72 at the corrected rate. 1080p at 96 spp: 2.6 to 5.7 s per exterior frame, plus about 11 s scene build per container.
| city | c1: 18 frames 960x540 x32 | 146 | 0.124 |
| city | c2: 12 frames 960x540 x32 | 9 | 0.008 |
| city | c2: 12 frames 960x540 x32 | 23 | 0.020 |
| city | c2: 12 frames 960x540 x32 | 47 | 0.040 |
| city | c2: 12 frames 960x540 x32 | 89 | 0.076 |
| city | c3: 9 frames 1920x1080 x32 | 79 | 0.067 |
| building | b0: failed start, own typo | 23 | 0.02 |
| building | b1: 16 frames 960x540 x32 | 92 | 0.078 |
| building | b2: 5 frames 1920x1080 x48 | 58 | 0.049 |
| city | c4: 9 frames 1920x1080 x32 | 83 | 0.071 |
| city | sw1: 57 frames 320x180 x32 | 150 | 0.128 |
| building | b3: 14 frames 960x540 x32 | 66 | 0.056 |
| city | final: 10 frames 1920x1080 x96 | 126 | 0.107 |
| city | final: 6 frames 1920x1080 x96 | 67 | 0.057 |
| building | b3: 14 frames 960x540 x32 | 63 | 0.054 |
| building | b3: 14 frames 960x540 x32 | 105 | 0.089 |
| building | b4: 5 frames 1920x1080 x64 | 75 | 0.064 |
| building | b5: 12 frames 960x540 x32 | 44 | 0.037 |
| building | b5: 12 frames 960x540 x32 | 41 | 0.035 |
| city | d1: 15 frames 960x540 x32 | 168 | 0.143 |
| building | b5: 12 frames 960x540 x32 | 102 | 0.087 |
| city | d2: 6 frames 1920x1080 x96 | 80 | 0.068 |
| city | d2: 2 frames 1920x1080 x96 | 31 | 0.026 |
| building | b6: 12 frames 960x540 x32 | 93 | 0.079 |
| building | b7: 8 frames 960x540 x32 | 68 | 0.058 |
| building | b8: 6 frames 1920x1080 x96 | 88 | 0.075 |
| building | b9: 4 frames 960x540 x32 | 60 | 0.051 |
| building | b10: 2 frames 960x540 x32 | 33 | 0.028 |

Round 4, FIRE AND BIRDS. Fire cache lives in the Modal Volume hagia-cache (copy in cache/, 1.7 GB). Rebake with tools/modal_bake.py (it empties that folder of the Volume first, so do not render frames 0 to 285 meanwhile).
| fire | 10 render runs, 540p and 1080p (one failed on a syntax error, two ran while a bake had emptied the cache) | 653 | 0.555 |
| fire | 6 gas bakes, 8 CPU cores, price estimated from Modal's CPU rate | CPU | 0.69 |
| building | c1f: 12 frames 1920x1080 x48 | 129 | 0.11 |
| building | c2f: 5 frames 1920x1080 x48 | 75 | 0.064 |
| building | c3f: 12 frames 1920x1080 x48 | 102 | 0.087 |
| building | c4f: 3 frames 1920x1080 x48 | 46 | 0.039 |
| fire | round 4b: 5 render runs, 540p, 1080p and loop clips at 270p | 522 | 0.444 |
| fire | round 4b: bake of aisle2 (replaces aisle), 8 CPU cores, estimated | CPU | 0.09 |
Fire after round 4b: 10 to 11 s per 1080p frame.
