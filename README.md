# Guard Dog Snack Heist

[![make.fun bounty](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/competitions/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/Qolbyadha14/guard-dog-snack-heist/rank.svg)](https://make.fun/competitions/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/Qolbyadha14/guard-dog-snack-heist/reward.svg)](https://make.fun/competitions/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)

Entry for the make.fun bounty
[World's Worst Guard Dog: The Snack Heist](https://make.fun/competitions/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a).

A huge golden guard dog -- collar tag, red bowtie, eyes squeezed shut
with pride, tail wagging hard -- stands at the kitchen counter holding
a paper grocery bag wide open like the world's happiest bagger, while
a tiny squirrel on the counter, cheeks stuffed and grinning, shoves a
cookie bigger than itself off the counter edge into the bag, which is
already full of looted snacks. Completely wordless.

`main.py` is a deterministic, pure-stdlib Python 3.13 renderer (no
network, no randomness, no clock, no model calls). It draws the scene
at 2x, box-downsamples it, and writes a 1024x1024 PNG to
`/output/entry.png` (falling back to `./entry.png` for local runs).

Run it with:

```sh
python3 -P -s main.py
```
