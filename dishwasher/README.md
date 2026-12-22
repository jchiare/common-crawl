# A small countertop dishwasher for one fixed set of 36 pieces

A 12 V machine you build with a drill. It washes 6 plates, 6 bowls, 6 cups and 18 pieces of cutlery in a rack that is also their storage. This is a design. Nothing here has been built or tested with real water yet.

## Read this first

1. **$100 is not achievable.** The machine and two racks cost about **$545**. The cheapest version that still works safely is about **$475**. With two sets of dishes, tools and shipping you will spend about **$1000**, or about **$820** if you start with one rack. See [docs/PARTS.md](docs/PARTS.md).
2. **Washed in 8 minutes: yes. Fully dry in under 15 minutes: no.** Expect dry cutlery after about 25 minutes, plates 40, bowls 50, and cups 75 or more. Water leaves the dishes slowly: even with a loud blower and a 1000 W mains heater, my simulator needs 26 minutes. So "12 V only" and "dry in 15 minutes" cannot both be true, and I kept the safe one.
3. **It matters less than it sounds.** The other rack is clean and in use while this one dries.
4. **The jets do not directly reach every surface.** With normal drilling errors, a jet or its run-off covers about 75 to 95% of each dirty side, but only 25 to 65% of the backs. Cup outsides, including the rim you drink from, are the weakest at about 25%. The rest depends on splash. Week 1 of the build tests this for about $210 plus tools, before you buy the rest.
5. **It is big.** It needs about 1200 x 510 mm of counter (the leak tray plus the electronics box beside it) and is about 480 mm tall, so it does not fit under standard wall cabinets. Tape that outline on your counter before you buy anything.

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
sim/out/test_cycle dry        # drying times
python3 design/checks.py      # all the math
python3 design/run.py 48      # jet coverage, with 48 sloppy builds
python3 design/parts.py       # does anything collide?
python3 design/draw.py        # drawings and drill templates
python3 design/bom.py         # parts list, from design/parts.csv
```

If your dishes or tub measure differently, change the numbers at the top of `design/geometry.py`, run `python3 design/choose.py`, then the commands above. Everything follows.
