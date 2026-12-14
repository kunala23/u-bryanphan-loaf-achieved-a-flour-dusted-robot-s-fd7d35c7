# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/kunala23/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/kunala23/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot — apron and face dusted white, one glowing eye
wide with hope and the other squinting with pride — hoists a hilariously
lopsided sourdough loaf on a tilting board. The loaf's tall dome slumps into a
sagging lobe that droops over the board's edge, crumbs tumbling, while flour
clouds burst at both ends and the tipped flour sack at its feet tells the
story of the fight it lost.

## How it works

`main.py` is a single deterministic Pillow program. It draws the whole scene
procedurally at 2× supersampling — warm tiled kitchen, arched window and
sunbeam, shelf of jars, the robot with its flour-smeared apron and heart
patch, the scored and flour-dusted loaf, spilled flour, egg bowl and rolling
pin — then downscales to a 1024×1024 PNG and writes it to
`/output/entry.png`. Seeded randomness keeps every run byte-identical.

## Run

```sh
python3 -P -s main.py
```

Requires Python 3 with Pillow. No network, no inputs, no secrets.
