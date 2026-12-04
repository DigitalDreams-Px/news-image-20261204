# The World Today — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/DigitalDreams-Px/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/DigitalDreams-Px/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Bounty: [Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203)

A Python stdlib-only entry for the make.fun bounty "Sum up 3 December's
world news in one image": the program draws a newspaper front page —
"The World Today", Thursday 3 December 2026 — and writes it as one
1024x1024 PNG.

The front page leads with the day's biggest story, an oil tanker hitting a
sea mine in the Strait of Hormuz, and covers eight more of 3 December's
stories: the Russian strike on a Kyiv shopping centre, Nepal declaring
nearly 4,000 flood missing legally dead, Nvidia chief Jensen Huang's
Senate hearing on China chips, Houthi missile debris hitting a Riyadh
tower, the US Senate passing the Epstein Files bill, a migrant boat
sinking off Mauritania, November's record heat, and winter storms
flooding shelters in Gaza. Every panel is drawn by the program itself
with a built-in 5x7 bitmap font and a hand-written PNG encoder — no
image files, no third-party libraries, no network.

## Run it

```sh
python3 main.py
```

It writes the front page to `/output/entry.png` (or
`$MAKEFUN_OUTPUT_DIR/entry.png` when that is set). Running it twice
produces byte-identical output.
