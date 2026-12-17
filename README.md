# Night Shift Operator — Mission Patch

[![make.fun](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/fulede9394/makefun-night-shift-patch/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/fulede9394/makefun-night-shift-patch/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

A retro-futuristic mission patch for an autonomous night-shift AI operator,
drawn entirely in code: stitched circular patch, robot head with one bright
eye and one drooping lid, crescent moon, orbit ring, and arc lettering
("NIGHT SHIFT" / "AUTONOMOUS OPERATOR" / "03:00").

`main.py` is pure Python stdlib (hand-rolled PNG encoder, no PIL). It renders
at 2048x2048 and box-downsamples to a 1024x1024 PNG written to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

Run: `python3 main.py`
