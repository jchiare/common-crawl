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

## Check the tub first

Hold a 3/4 in elbow in the tub's bottom front left corner, with its centre 49 mm above the floor. Its centre must be able to sit 16 mm from the end wall and 15 mm from the front wall. If the corner is too round for that, shorten the pipes and move the header inwards in `design/geometry.py` before you cut anything.

## Make the pipe frame

1. Push the header together from 3/4 in pipe: tees at B1, B2, B3 and the feed, elbows at both ends. The front elbow and the B1 tee are only 52 mm apart, so saw 6 mm off each of the two facing ends first. Use a bushing where each 1/2 in pipe joins. If a bushing's lip reaches past 32 mm from the header centre, saw about 5 mm off that tee's branch, or it will cover the first hole.
2. Cut two risers so the top pipe centres sit 231 mm above the header centre, which is 280 mm above the tub floor. The pipe itself is shorter than 231, because the elbows add length: dry-fit one and measure. The back riser (R) goes straight up. Push the top of the front one (F) 9 mm outwards in its loose joint, so F sits 208 mm in front of the rack's centre line. Without that the cups catch on its elbow.
3. Push the five 1/2 in pipes in. Cut the **far end** of each at 530 mm from the header centre.
4. Take them out. Tape the paper template round each pipe, **print side out**, with the bold line on the far end. The top edge of the paper goes on the side facing the back of the tub, and the paper wraps over the top towards the front.
5. Drill **one hole** on pipe F, put it back, and look: it must point across the tub towards the back, over the dishes. If it points at the front wall, the paper is on backwards. Then drill the rest. Each hole goes through one wall only, straight towards the middle of the pipe.
6. Check the angles with the template marks. Lock each joint with one short stainless screw. Do not glue anything.
7. Clamp the 1-1/8 in hose from the wash pump over the feed tee's branch. It will be slightly loose, so wrap the tee with silicone tape first. **Take the rubber one-way valve out of the pump's outlet**, so dirty water can drain back out of the pipes. Keep the valve away from children.
8. Make the stand: two floor strips, 265 x 44, with 1 in holes 60 and 240 mm from the front end, each on small 12.7 mm pads so water can flow under. Under each floor pipe, screw on a 12.7 mm scrap plus 3 mm of silicone mat, and cable-tie the pipe down. The rack's legs drop into the holes, so rack and jets always line up.
9. Hang the free ends of F and R from small holes just under the tub rim with cable ties. **Never drill the tub lower than 240 mm from the floor.** The deepest the water can ever be is 78 mm.

## Make a rack (twice)

1. Cut the board using drawing 5.
2. Drill the holes with a guide block, using the templates.
3. Cut the TIG rod: 24 pins of 100 mm, 12 of 60 mm (behind the bowls), 12 of 40 mm (behind the plates), 12 of 27 mm (bowl toes), 18 of 121 mm. **File every end round.** Tap them in flush with the bottom of the board. If they are loose, drill the rest with the 7/64 in bit.
4. Bolt tie 1 on **top** of boards A and B, and ties 2 and 3 **under** them. Bolt bar C, the tie and foot D together with the 5 in bolts and plain nuts, using pieces of 3/4 in pipe as spacers: 50 mm above the tie, 20 mm below. The 20 matters: it sets the height at which the jets hit the cutlery.
5. Bolt a 3/4 in cap under each leg position and push in a 73 mm leg.
6. Tie a rope loop at each end for lifting.

## Put it together

1. **Base.** Seal the plywood. Screw blocks to it from below: right end 50 mm higher than the left, front 20 mm higher than the back, with extra blocks under the middle where the rack legs stand. Screw a small stop block against the tub's low left end and low back side. Water must run to the back left corner. Put it in the leak tray with the tub about 15 mm forward of centre.
2. **Pumps.** In the back left corner: drain pump lowest, then the wash pump. Fold the mesh into a fence round both.
3. **Float and probe.** Hang them from pipe R on a strip of spare board (13/32 in hole for the float). Set the float so it drops when about 1.5 L is left (35 mm deep in the corner).
4. **Holes for hoses.** In the back wall, about 250 mm above the floor, above the pumps and left of the cutlery, drill three 5/8 in holes: two for the hoses and one for the cables. Pass the bare cable ends through, then wrap the bundle in silicone tape until it plugs the hole. Let the cables hang in a loop over the leak tray before they go to the box. That is below pipe R and leaves 40 mm of plastic above them. Nothing may cross the rim, or the lid will not sit flat.
5. **Drain hose.** From the drain pump, up, out through its hole, down to the sink. Make a 3 mm hole in the part **inside the tub**, just before it leaves, **facing down into the tub**. Clip the far end so it cannot fall out of the sink or sit in water.
6. **Rinse jug.** Beside the tub, lid on, small pump inside. Its hose goes through the second hole and ends above the water. Same 3 mm hole, inside the tub, facing down.
7. **Lid.** Bolt the two bin lids on top of the tub lid. **Then** cut the two 100 x 120 openings with a knife, through both layers. In the bottoms of the two bins (their tops, once upside down) cut a 110 mm round hole for the fan and a 100 x 100 opening for the air to leave ([drawing 7](../drawings/7-lid.svg)). Hang a strip of baking mat 110 mm deep under the lid, 45 mm left of centre, so the air must go down through the dishes. The bins latch on upside down. The fan sits on the front end of the left one, blowing in, with the finger guard on top.
8. **Lid switches.** One at each end, on spare board blocks bolted just under the rim. A plastic finger on the lid presses each lever.
9. **Electronics box.** The third bin goes outside the leak tray, at the end away from the sink, raised above tray level. Button in its face (5/8 in hole). Bring every wire in through the underside after a drip loop, and hold it with a cable tie. The power brick stays outside the box, off the floor of the counter.

## Wiring

Use [drawing 8](../drawings/8-wiring.svg). There is no soldering. Every +12 V, ground and motor wire is the 16 gauge wire. Thin jumper wires are only for the Uno's signal pins.

| From | To |
|---|---|
| Brick + | Fuse, then the +12 V side of the screw strip |
| +12 V | Uno VIN, relay board DC+, master relay 30, lid switch 1 |
| Lid switch 1, then lid switch 2 | Master relay 86, and the sensor's + screw terminal |
| Master relay 87 | Motor power: COM on all four relays |
| Relay NO 1, 2, 3, 4 | Wash pump, drain pump, rinse pump, fan (+ wires) |
| Brick - | Ground side of the strip: Uno GND, relay board DC-, master relay 85, sensor -, probe -, all motor - wires |
| Uno 5V | Probe + only |
| Uno D2, D3, D4 | Button, float, probe data (other side of button and float to a GND screw on the shield) |
| Uno D5, D6, D7, D8 | Relay IN1, IN2, IN3, IN4 |
| Uno D9, D10, A0 | Button light +, buzzer +, sensor S (light - and buzzer - to a GND screw on the shield) |

**Check two things.** Leave all four yellow jumpers on the relay board on **H**. The board's PWR light is always on. With the Uno running and nothing pressed, **LED1 to LED4 must all be off**; if one is lit, stop and find out why before you connect a motor. Put a diode across each motor and the master relay coil, stripe to +.

**Load the code:** install the Arduino IDE, add the libraries OneWire and DallasTemperature, open `firmware/dishwasher/dishwasher.ino`, choose Arduino Uno and press Upload.

## The cycle

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Wash: START, lid shut, water 42 to 60 °C
    Wash --> Drain1: 4 min
    Drain1 --> Fill: tub empty
    Fill --> Rinse: 1 min
    Rinse --> Drain2: 1 min
    Drain2 --> Dry: tub empty
    Dry --> Clean: 75 min
    Clean --> Idle: lid opened
    Wash --> Paused: lid opened (any running step)
    Paused --> Wash: lid shut and START
    Wash --> Fault: something wrong
    Fault --> Wash: fix it, START (it checks again)
```

| Light | Meaning | Do this |
|---|---|---|
| Off | Not running. **Not clean** | If there is water in the tub, hold START 3 seconds to empty it, then start again |
| Solid | Running | Keep the lid on |
| Long on, long off | Clean | Unload |
| Fast blink | Lid is open | Close it, press START. After 10 minutes the light goes off |
| Flickers while you press | A lid switch is not pressed | Push the lid down |
| 1 short blink, then a gap | No water | Pour in 5 L, press START |
| 2 blinks | Water too cold or hot, or probe unplugged | Fix, press START. If old water was left in the tub, hold START 3 seconds to empty it first. If the tap is cool, an adult adds about 0.5 L of just-boiled water first. If it came after the wash, the jug was too hot: refill it, then START |
| 3 blinks | Leak, or not enough water | **Leave the lid on for 90 seconds** while it pumps out. Then unplug and look in the tray. If the tray is dry, you probably poured too little: fill both to 5 L, add powder, press START. Add no water before the 90 seconds are up: it would be pumped away, and START does nothing until then |
| 4 blinks | Drain blocked | Clear the hose or mesh, press START. |
| 5 blinks | Rinse jug empty | Fill it, press START. If there is already water in the tub, check the float and its wire, and add no more |

**The one-minute rule:** if the lid was off for more than a minute in the middle of a cycle, START only empties the tub, because the dishes may have been swapped. Then wash again.

Faults also beep for 10 seconds. Hold START for 3 seconds at any time to cancel and empty the tub.

Whenever the tub has been emptied early, the powder went with it. Start again from step 2 below, with new hot water and new powder.

## Using it

1. Scrape the plates. Load the dirty rack. An adult puts the knives in, **blade down**. Carry the rack level and lower it in. Check that every plate and bowl still **leans towards the pump end**; push back any that flopped over.
2. Run the tap until it is fully hot. Fill the jug with 5 L **first**.
3. Fill the tub **last**, up to your 5 L mark (you make it in week 4) with any big pot, add 1 teaspoon of dishwasher powder, put the lid on and press START straight away. The water cools quickly on the cold rack.
4. When the light goes long on, long off, lift the rack out. It is now the clean rack. You can take it out early, but cups will still be wet inside.
5. Leave the lid off so the tub dries. Rinse the mesh every day.

Kettle water is for an adult only: at most 0.75 L in the tub and 0.75 L in the jug, always added to tap water that is already there.

## Eight-week plan

Each week has one test. Do not go on until it passes.

| Week | Build | Pass if |
|---|---|---|
| **1** | **Riskiest question: do low-pressure jets clean a plate, and does the pump start on this brick?** Prop the tub on books as in the finished machine: the end away from the pump 50 mm higher, the front 20 mm higher, the pump in the low back corner. Pour in 5 L. Put pipes B2 and B3 in two tees at their real spacing (64 mm). Drill only the four holes for plate 1 (`pipe-holes.csv`). Leave a third tee arm open into the tub, and part-block it until a jet pointed straight up rises about 0.8 m: that matches the real pressure. Stand a plate over a 110 mm gap between two boards, 90 mm above the floor, leaning 8°. Smear it with egg, ketchup and butter and spray for 4 minutes at 40 °C with the tub's lid laid on top. Pull the plug before you lift the lid | Pump starts 20 times out of 20, and the eating side is clean to a dry finger. Expect the odd missed patch: these jets cover about 75 to 80% directly. If food stays where a jet does hit, stop and fix that before buying anything else. If the pump fails to start even once, swap the brick for the 15 A one in the parts list, keep the 7.5 A fuse, and repeat the 20 starts |
| 2 | Measure the real dishes and tub, update `geometry.py`, print templates. Test five pins in scrap board, then slots for one plate and one bowl. Dry one wet plate and one wet cup with the fan, and note the minutes until a tissue stays dry inside the cup | Pins hold with a firm pull. The plate and bowl stay leaning when you tilt and shake the board, the bowl by at least 17°. You know how long a real cup takes to dry |
| 3 | Rack 1 | All 36 pieces sit still when you shake it, and lift out freely |
| 4 | Pipe frame, tub with its wall holes, tray and blocks. Keep the tub's own lid on, still uncut, and look through the sides. Time each small pump with its real hose: it must move 5 L in under 50 seconds. Measure 5 L into the tub with the rack in and **mark the water line** on the clear wall at the pump corner. Run the pump from the brick with that water and all dishes loaded, for 10 minutes. Then pour 5 L of hot tap water over the cold rack and read the thermometer. Last, an adult runs the pump for 10 minutes with the hottest water you will ever use. **There is no lid switch yet, so pull the plug before lifting the lid** | No drop in the tray, every jet hits its dish (look at cutlery and cup rims first), the pump does not gulp air, and the jets never stop in the hot run. The pipes drain empty when the pump stops. If it gulps, use 6 L. If the hot water reads below 43 °C, lower `min_start_c` or add kettle water |
| 5 | Cut the lid and fit the bins, fan and lid switches. Electronics on the table, motors not connected. Then connect them one by one | LED1 to LED4 are off when idle. Opening either lid switch stops everything. All 5 fault codes appear when you cause them |
| 6 | Everything together. Cold cycles, then hot with detergent. Pull the plug mid-cycle. Watch both 3 mm hose holes and look for kinks in the hoses when hot. Start the pump 20 times | Three full cycles with no water outside the tub. The button light never goes out when the pump starts |
| 7 | Rack 2. Real dinners at your own home. Tune the wash and dry times in `cycle.h` | Five dinners in a row clean, cup rims and cutlery included, and dry |
| 8 | Beta test at your family's house | They use it for a week without calling you |

**Week 1 costs about $215 plus tools and shipping (about $230 with the 6-pack of plates), and answers the question that could sink the project.** It buys the pump, brick, cord, fuse, wire, lever connectors, tub, 1/2 in and 3/4 in pipe, tees, bushings, caps, pump hose, silicone tape, a thermometer and one plate. The bowl, cup and cutlery can wait for week 2.

**What to write down in the beta:** food left on which piece, which pieces are still wet at the end, time to dry, noise complaints, and every blink code.
