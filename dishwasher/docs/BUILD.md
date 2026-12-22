# Build and use

All sizes are in mm unless they are drill sizes. "Left" is the pump end, "front" is the cup side.

## Drawings

| | |
|---|---|
| [1 End view and jets](../drawings/1-end-view.svg) | [2 Front view](../drawings/2-front-view.svg) |
| [3 Plan view](../drawings/3-plan-view.svg) | [4 Rack boards](../drawings/4-rack-boards.svg) |
| [5 Cutting plan](../drawings/5-cutting-plan.svg) | [6 Pipe frame](../drawings/6-pipe-frame.svg) |
| [7 Lid](../drawings/7-lid.svg) | [8 Wiring](../drawings/8-wiring.svg) |

[templates.pdf](../drawings/templates.pdf) has full-size paper templates. Print at 100% and check the 100 mm line with a ruler. Every hole is also listed in [rack-holes.csv](../drawings/rack-holes.csv) and [pipe-holes.csv](../drawings/pipe-holes.csv).

![End view](../drawings/1-end-view.svg)

![Plan view](../drawings/3-plan-view.svg)

## Make the pipe frame

1. Cut five 1/2 in spray pipes. They run from the header to 530 mm from its centre.
2. Tape the paper template round each pipe. Clamp the pipe between two boards and drill. Each hole goes through **one wall only**, straight towards the middle of the pipe.
3. Push the header together from 3/4 in pipe, with tees at B1, B2, B3 and the feed, and elbows at both ends. Use a bushing where each 1/2 in pipe joins.
4. Add the two risers and top elbows, then pipes F and R at 280 mm high.
5. Check the angles with the template marks. Then lock each joint with one short stainless screw. Do not glue anything.
6. Clamp the 1-1/8 in hose from the wash pump over the branch of the feed tee. Wrap the tee with silicone tape if it is loose.
7. Hang the free ends of F and R from two small holes just under the tub rim with cable ties. **Never drill the tub lower than 290 mm from the floor.**

## Make a rack (twice)

1. Cut the board using drawing 5.
2. Drill the holes with a guide block, using the templates.
3. Cut the TIG rod: 24 pins of 100 mm, 24 of 40 mm, 18 of 121 mm. **File every end round.** Tap them in flush with the bottom of the board. If one is loose, use the next smaller drill.
4. Bolt boards A and B onto the three ties. Bolt the cutlery bar C, the tie and foot D together with the 5 in bolts, using pieces of 3/4 in pipe as spacers: 50 mm above the tie, 30 mm below.
5. Bolt a 3/4 in cap under each leg position and push in a 73 mm leg.
6. Put silicone caps on the plate and bowl pins. Tie a rope loop at each end for lifting.

The four legs drop into 1 in holes in two floor strips (230 x 44, holes 25 and 205 from the front end), which stand on small 12.7 mm pads so water can flow under. That puts each rack in the same place every time.

## Put it together

1. Tray, then the board, then blocks: right end 50 mm higher than the left, front 20 mm higher than the back. Water must run to the back left corner.
2. In the back left corner: drain pump lowest, then the wash pump. Fold the mesh into a fence round both.
3. Hang the float and the temperature probe from pipe R on a strip of spare board. Set the float so it drops when about 0.7 L is left.
4. Drain hose: up over the back rim, a 3 mm hole at the very top, then down to the sink. Clip it so it cannot fall out of the sink.
5. Rinse jug: beside the tub, lid on, small pump inside, hose over the rim ending above the water, 3 mm hole at the top.
6. Lid: cut two 100 x 120 openings and bolt the two bin lids over them. The bins latch on upside down. The fan sits on the front end of the left one, blowing in, with the finger guard on top.
7. Lid switches: one at each end, on spare board blocks bolted just under the rim. A plastic finger on the lid presses each lever.

## Wiring

Use [drawing 8](../drawings/8-wiring.svg). There is no soldering.

| From | To |
|---|---|
| Brick + | Fuse, then the +12 V connector |
| +12 V | Uno VIN, relay board JD-VCC, master relay 30, lid switch 1 |
| Lid switch 1, then lid switch 2 | Master relay 86 |
| Master relay 87 | Motor power: COM on all four relays, and sensor + |
| Relay NO 1, 2, 3, 4 | Wash pump, drain pump, rinse pump, fan (+ wires) |
| Brick - | Ground: Uno GND, relay board GND, master relay 85, sensor -, all motor - wires |
| Uno 5V | Relay board VCC, probe +, sensor + pin if it has one |
| Uno D2, D3, D4 | Button, float, probe data (other side of button and float to ground) |
| Uno D5, D6, D7, D8 | Relay IN1, IN2, IN3, IN4 |
| Uno D9, D10, A0 | Button light +, buzzer +, sensor S |

**Before you connect the Uno:** take the jumper off the relay board. With the jumper on, 12 V can reach the Uno and kill it. Check with the multimeter that VCC and JD-VCC are not joined. Put a diode across each motor and the master relay coil, stripe to +.

**Load the code:** install the Arduino IDE, add the libraries OneWire and DallasTemperature, open `firmware/dishwasher/dishwasher.ino`, choose Arduino Uno and press Upload.

## The cycle

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Wash: START, lid shut, water 45 to 62 °C
    Wash --> Drain1: 4 min
    Drain1 --> Fill: tub empty
    Fill --> Rinse: 1 min
    Rinse --> Drain2: 1 min
    Drain2 --> Dry: tub empty
    Dry --> Clean: 60 min
    Clean --> Idle: lid opened
    Wash --> Paused: lid opened (any running step)
    Paused --> Wash: lid shut and START
    Wash --> Fault: something wrong
    Fault --> Idle: fix it, START
```

| Light | Meaning | Do this |
|---|---|---|
| Solid | Running | Keep the lid on |
| Slow blink | Clean | Unload |
| Fast blink | Lid is open | Close it, press START |
| 1 blink | No water | Pour in 5 L |
| 2 blinks | Water too cold or hot, or probe unplugged | Fix, press START twice |
| 3 blinks | Leak | Unplug, look in the tray |
| 4 blinks | Drain blocked | Clear the hose or mesh, press START |
| 5 blinks | Rinse jug empty | Fill it, press START |

Hold START for 3 seconds at any time to cancel and empty the tub.

## Using it

1. Scrape the plates. Load the dirty rack. An adult puts the knives in, **blade down**.
2. Lower the rack in. Pour 5 L of hot tap water into the tub and 5 L into the jug.
3. Add 1 teaspoon of dishwasher powder. Lid on. Press START.
4. When it blinks slowly, lift the rack out. It is now the clean rack.
5. Leave the lid off so the tub dries. Rinse the mesh every day.

## Eight-week plan

Each week has one test. Do not go on until it passes.

| Week | Build | Pass if |
|---|---|---|
| **1** | **Riskiest question: does one row of low-pressure jets clean a plate, and does the pump start on this brick?** Buy the pump, brick, fuse, 1/2 in pipe, tub, and one plate, bowl and cup (about $150). Drill one plate's worth of holes from the template. Join that pipe to one arm of a tee and leave the other arm open into the tub, then part-block the open arm until a jet pointed straight up rises about 0.8 m. That matches the real machine's pressure. Now spray a plate smeared with egg, ketchup and butter for 4 minutes at 40 °C | Pump starts 20 times out of 20, and the plate is clean to a dry finger. If not, fix this before buying anything else |
| 2 | Measure the real dishes and tub, update `geometry.py`, print templates. Test five pins in scrap board. Weigh a wet plate, dry it with the fan, weigh it again | Pins hold with a firm pull. You know the real grams of water |
| 3 | Rack 1 | All 36 pieces sit still when you shake it, and lift out freely |
| 4 | Pipe frame, tub, tray and blocks. Run the pump by hand with cold water for 10 minutes | No drop in the tray, every jet hits its dish, the pump does not gulp air |
| 5 | Electronics on the table, motors not connected. Then connect them one by one | Opening either lid switch stops everything. All 5 fault codes appear when you cause them |
| 6 | Everything together. Cold cycles, then hot with detergent. Pull the plug mid-cycle | Three full cycles with no water outside the tub |
| 7 | Rack 2. Real dinners at your own home. Tune the wash and dry times in `cycle.h` | Five dinners in a row clean and dry |
| 8 | Beta test at your family's house | They use it for a week without calling you |

**The week 1 test costs about $150 and answers the question that could sink the project.** At 7.9 kPa a jet pointed straight up should rise about 0.8 m, which lets you check pressure without a gauge.

**What to write down in the beta:** food left on which piece, grams of water left at the end, time to dry, noise complaints, and every blink code.
