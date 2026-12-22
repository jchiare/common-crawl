# A small countertop dishwasher for one fixed set of 36 pieces

A 12 V machine you build with a drill. It washes 6 plates, 6 bowls, 6 cups and 18 pieces of cutlery in a rack that is also their storage. This is a design. Nothing here has been built or tested with real water yet.

## Read this first

1. **$100 is not achievable.** The machine and two racks cost about **$520**. The cheapest version that still works safely is about **$450**. See [docs/PARTS.md](docs/PARTS.md).
2. **Washed in 8 minutes: yes. Fully dry in under 15 minutes: no.** Expect the dishes to be dry about an hour after you press START. Drying them in 7 minutes needs at least 360 W of heat, and really about 700 W. At 12 V that is 30 to 60 amps. So "12 V only" and "dry in 15 minutes" cannot both be true, and I kept the safe one.
3. **It matters less than it sounds.** The other rack is clean and in use while this one dries.
4. **The jets do not directly reach every surface.** About 80 to 100% of each dirty side gets a direct jet or its run-off, but only 30 to 70% of the backs. The rest depends on splash. Week 1 of the build tests this for about $150, before you buy the rest.

## Files

| Open this | For |
|---|---|
| [web/dishwasher.html](web/dishwasher.html) | Animation and simulator. Download it and open it in a browser |
| [docs/DESIGN.md](docs/DESIGN.md) | Assumptions, choices, the math, my review of my own design, what I could not verify |
| [docs/BUILD.md](docs/BUILD.md) | Drawings, assembly, wiring table, how to use it, 8-week plan |
| [docs/PARTS.md](docs/PARTS.md) | Parts, prices, links, tools, 3D printer advice |
| [drawings/templates.pdf](drawings/templates.pdf) | Full-size paper drill templates |
| [firmware/dishwasher/](firmware/dishwasher/) | Arduino code. `cycle.h` is the state machine |

## Run it yourself

```
pip install numpy scipy reportlab ziglang
python3 sim/build.py          # tests the firmware and rebuilds the web page
python3 design/checks.py      # all the math
python3 design/run.py 24      # jet coverage, with 24 sloppy builds
python3 design/parts.py       # does anything collide?
python3 design/draw.py        # drawings and drill templates
```

If your dishes or tub measure differently, change the numbers at the top of `design/geometry.py`, run `python3 design/choose.py`, then the commands above. Everything follows.
