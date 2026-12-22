# Countertop dishwasher MVP

A design for a small 12 V dishwasher you can build with a drill and hand tools. Nothing here has been built yet; every result is calculated.

Open `index.html` in a browser. It holds the whole plan: drawings, parts, wiring, maths, build order, and an animated simulator running the real firmware.

| Folder | What it is |
|---|---|
| `firmware/dishwasher` | Arduino Nano sketch. All logic is in `cycle.h` |
| `sim` | Simulator that runs `cycle.h` against a pretend machine |
| `design` | Geometry (`jets.py`), fit check (`check.py`), maths (`calc.py`), drawings, parts list, page text |

Change something, then rebuild everything, including the page:

    pip install numpy
    sh sim/build.sh

It needs g++ and Python 3. Without clang the page keeps its old simulator.
