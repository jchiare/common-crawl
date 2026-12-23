# Build and use

All sizes are in mm unless they are drill sizes. "Left" is the pump end, "front" is the cup side.

## Drawings

| | |
|---|---|
| [1 End view and jets](../drawings/1-end-view.svg) | [2 Front view](../drawings/2-front-view.svg) |
| [3 Plan view](../drawings/3-plan-view.svg) | [4 Rack boards](../drawings/4-rack-boards.svg) |
| [5 Cutting plan](../drawings/5-cutting-plan.svg) | [6 Pipe frame](../drawings/6-pipe-frame.svg) |
| [7 Lid](../drawings/7-lid.svg) | [8 Wiring](../drawings/8-wiring.svg) |

**Paper templates, full size.** Have [templates-one-sheet.pdf](../drawings/templates-one-sheet.pdf) printed at a copy shop as one 24 x 36 in engineering print at 100%. Both 500 mm lines must measure 499 to 501 mm, or ask for a reprint. Or print the nine pages of [templates.pdf](../drawings/templates.pdf) at home and tape them together; print pages 4 to 6 twice, because strips C and D need one bar template each. After week 1 you only need [rack-holes.csv](../drawings/rack-holes.csv) and [pipe-holes.csv](../drawings/pipe-holes.csv) for checking.

![End view](../drawings/1-end-view.svg)

![Plan view](../drawings/3-plan-view.svg)

## Check the tub first

Hold a 3/4 in elbow in the tub's bottom front left corner, with its centre 49 mm above the floor. Its centre must be able to sit 16 mm from the end wall and 15 mm from the front wall. If the corner is too round for that, shorten the pipes and move the header inwards in `design/geometry.py` before you cut anything.

## Make the pipe frame

1. Push the header together from 3/4 in pipe: tees at B1, B2, B3 and the feed, elbows at both ends. The front elbow and the B1 tee are only 61 mm apart, so saw 4 mm off the end of the tee that faces the elbow. If they still touch before the centres are 61 mm apart, saw a little more. The feed tee's centre sits 62 mm from the back elbow's centre, so those two just touch. Use a bushing where each 1/2 in pipe joins. If a bushing's lip reaches past 32 mm from the header centre, saw about 5 mm off that tee's branch, or it will cover the first hole.
2. Cut two risers so the top pipe centres sit 231 mm above the header centre, which is 280 mm above the tub floor. The pipe itself is shorter than 231, because the elbows add length: dry-fit one and measure. Both go straight up. F ends 208 mm in front of the rack's centre line and R 176 mm behind it.
3. Push the five 1/2 in pipes in. Cut the **far end** of each at 530 mm from the header centre.
4. Take them out. Tape the paper template round each pipe, **print side out**, with the bold line on the far end. The long edge with the printed words runs along the **underside** of the pipe. The paper goes up the back side first, over the top, and down the front. The lines marked BACK, TOP and FRONT must end up on those sides.
5. Drill **one hole** on pipe F, put it back, and look: it must point across the tub towards the back, over the dishes. If it points at the front wall, the paper is on backwards. Then drill the rest. Each hole goes through one wall only, straight towards the middle of the pipe.
6. Check the angles with the template marks. One short stainless screw per joint. Where a spray pipe goes in, one screw through fitting, bushing and pipe does both joints. Do not glue anything.
7. Clamp the 1-1/8 in hose from the wash pump over the feed tee's branch. It will be slightly loose, so wrap the tee with silicone tape first. **Take the rubber one-way valve out of the pump's outlet**, so dirty water can drain back out of the pipes. Keep the valve away from children.
8. Make the stand from two floor strips, 250 x 50, and two rails, 200 x 26. In each strip drill two 1 in leg holes, 50 and 230 mm from the front end and 17 mm from one long edge. Stand a rail on edge along the other long edge, sticking out 8 mm at the front. Fix it with three 1 in **pan-head** stainless screws from below, and put a fourth one, only 1/2 in long, between the leg holes. The screw heads are the feet: they keep the strip 2 to 3 mm off the tub floor so it rinses clean, so file them smooth. Place the strips with both rails towards the middle of the tub. Lay B1, B2 and B3 across the rails and cable-tie each one through a 1/4 in hole in the rail. No cable tie may cover a jet hole. The rack's legs drop into the holes, so rack and jets always line up.
9. Hang the free ends of F and R from small holes just under the tub rim with cable ties. **Never drill the tub lower than 240 mm from the floor.** The deepest the water can ever be is 78 mm.

## Make both racks

**Drill first, saw last.** Both cutting boards are drilled together, so you mark and drill everything once. Do not start until the scrap test in week 2 passes.

1. **Stack.** Lay one board on the other. Tape the paper template on top. Mark the pump end and the front edge on both boards.
2. **Lock.** Drill the 1/4 in tie-bolt holes through both boards and bolt the stack together with the 1-1/2 in bolts.
3. **Drill** everything else through both ([drawing 4](../drawings/4-rack-boards.svg)). For the 1/8 in pin holes: go through the top board with the guide block, take the guide off, then carry on through the lower board. Pull the bit out twice to clear the chips. The twelve 13/32 in holes sit exactly on the saw line. For the cup holes, drill only the pilot hole through both.
4. **Cutlery slots.** Drill both strips, C and D. Each slot is three 5/16 in holes in a row, straight through. That makes the bars for both racks. Trim the points between the holes with a knife until a fork slides through.
5. **Saw** ([drawing 5](../drawings/5-cutting-plan.svg)). Saw A from B through the middle of the 13/32 in holes: each hole becomes a **notch** in both boards. Only take the burr off the notches; do not round them away. Hole-saw the cup holes one board at a time.
6. **Pins.** Per rack, cut 44 pins of 121 mm from the TIG rod, seven from each rod. They are all the same. **File every end round.** Tap them in flush with the bottom of the board.
7. **Assemble.** Drill four 1/4 in holes in each tie, 17, 177, 215 and 247 mm from its front end. Bolt the two ties **under** boards A and B, one bolt in each board. At each cutlery end, put **two** long bolts through, each from the top: bar C, a 50 mm piece of 3/4 in pipe, the tie, an offcut of board, bar D, a nut. Both bolts share one offcut with holes 32 mm apart. The nut must clamp the whole stack; if the thread stops short of it, add washers under the nut. The offcut sets the height at which the jets hit the cutlery.
8. **Cutlery floor.** Screw the 12 mm strip along the middle of the underside of bar D with three 3/4 in screws, between slots. The cutlery stands on it, and water drains out at both ends of each slot. No knife tip can slip past it.
9. **Legs.** Bolt a 3/4 in cap under each leg position and push in a 73 mm leg.
10. **Ropes.** At the pump end, one loop goes through **both** 1/4 in holes, one in A and one in B. At the other end, one loop goes from the hole in A round the two long bolts. Make the loops at least 250 mm high. Always lift by both, never by one board.

**Only one rack?** Drill one board. Saw off bars C and D before you drill their slots, clamp them together, and drill both at once. Use the piece marked spare (250 x 50) as the second floor strip of the stand.

## Put it together

1. **Base.** Cut four feet from the 2x4: **20 mm** (back left, the pump corner), **38 mm** (front left), **68 mm** (back right) and **86 mm** (front right). Screw them under the plywood with their centres 540 x 390 mm apart, two pre-drilled screws each, from the top, heads sunk flush. Use 1 in screws and check that no tip shows underneath. Paint everything and put a scrap of silicone mat under each foot (after week 1). Set the tub flat on the plywood, and screw stop blocks against its low left end and low back side. Water must run to the back left corner. Stand it in the leak tray, tub about 15 mm forward of centre.
2. **Pumps.** In the back left corner: drain pump lowest, then the wash pump, at least 5 mm behind board B so the rack can come down past it. Fold the mesh into a fence round both.
3. **Float and probe.** Hang them from pipe R on a strip of spare board (13/32 in hole for the float). Set the float so it drops when about 1.5 L is left (35 mm deep in the corner).
4. **Holes for hoses.** In the back wall, about 250 mm above the floor, above the pumps and left of the cutlery, drill three 5/8 in holes: two for the hoses and one for the cables. Pass the bare cable ends through, then wrap the bundle in silicone tape until it plugs the hole. Let the cables hang in a loop over the leak tray before they go to the box. That is below pipe R and leaves 40 mm of plastic above them. Nothing may cross the rim, or the lid will not sit flat.
5. **Drain hose.** From the drain pump, up, out through its hole, down to the sink. Make a 3 mm hole in the part **inside the tub**, just before it leaves, **facing down into the tub**. Clip the far end so it cannot fall out of the sink or sit in water.
6. **Rinse jug.** Beside the tub, lid on, small pump inside. Its hose goes through the second hole and ends above the water. Same 3 mm hole, inside the tub, facing down.
7. **Lid.** Bolt the two bin lids on top of the tub lid. **Then** cut the two 100 x 120 openings with a knife, through both layers. In the bottoms of the two bins (their tops, once upside down) cut a 110 mm round hole for the fan and a 100 x 100 opening for the air to leave ([drawing 7](../drawings/7-lid.svg)). Hang a strip of baking mat 110 mm deep under the lid, 45 mm left of centre, so the air must go down through the dishes. The bins latch on upside down. The fan sits on the front end of the left one, blowing in, with the finger guard on top. Its lead is only 40 cm: cut the plug off, fold the bare ends double, and join + and - to 16 gauge wire in two 3-way connectors tied to the top of the lid, away from the air opening. Leave enough slack to lay the lid beside the tub.
8. **Lid switches.** One at each end, on spare board blocks bolted just under the rim. A plastic finger on the lid presses each lever.
9. **Electronics box.** The third bin goes outside the leak tray **at the pump end**, raised above tray level. Turn the machine so the pump end is the end away from the sink. Try the probe's 90 cm lead with its drip loop before you fix the box; it is the one lead that must reach without a joint. Do not stand the jug between the tub and the box. Button in its face (5/8 in hole). Bring every wire in through the underside after a drip loop, and hold it with a cable tie. The power brick stays outside the box, off the floor of the counter.

## Wiring

Use [drawing 8](../drawings/8-wiring.svg). There is no soldering. Every +12 V, ground and motor wire is the 16 gauge wire, **with red tape on both ends of every + wire**. Strip 11 mm, close the lever, tug every wire. Label the connectors with tape.

**The brick's cable has four wires inside: two + and two -.** With the brick **unplugged**, cut off the plug, strip the four ends and close each one in its own empty lever connector. Plug it in, touch the meter probes into the connectors to find the pairs, unplug it, and put red tape on the two + wires. Keep children away while you do this.

**In the box: 5-way lever connectors**

| Connector | Put these in |
|---|---|
| F | both brick + wires, fuse holder in |
| A: +12 V | fuse holder out, Uno VIN, relay board DC+, master relay 30, lid switch 1 |
| B: motor power | master relay 87, COM of all four relays |
| C: ground | both brick - wires, Uno GND, relay board DC-, link to D |
| D: ground | link to C, black wire to T at the tub, master relay 85, fan -, plain end of the relay diode |
| E: lid | lid switch 2, master relay 86, voltage sensor input +, striped end of the relay diode |

A wire goes from lid switch 1 to lid switch 2. A, B, C and D are exactly full, so an empty hole means a missed wire.

**At the tub, tied to the outside just above the cable hole, over the leak tray**

| Connector | Put these in |
|---|---|
| T (5-way) | black wires of the wash, drain and rinse pumps, black wire to D, plain end of the pump diode |
| Three 3-ways | wash pump + with relay NO1 and the striped end of the pump diode; drain pump + with NO2; rinse pump + with NO3 |
| Two 3-ways | the two float wires, each made longer with 16 gauge wire to D3 and GND |

If the rinse pump's lead does not reach, make its + joint where the lead ends, and join its black wire there in the spare 3-way with more wire on to T. The Rule pump's + wire may be brown. Fan + goes to NO4. Wrap these joints in silicone tape only after week 5 has passed. **A diode the wrong way round is a short circuit: the stripe goes to +.** The small pumps and the fan are brushless and need none.

**On the Uno's screw shield.** Every small part has its own GND screw.

| Screw | Part |
|---|---|
| D2, D3 | Button, float (other wire of each to GND) |
| D4, 5V, GND | Probe adapter: yellow wire in A, red in B, black in C, its small jumper on **PULL UP** |
| D5, D6, D7, D8 | Relay IN1, IN2, IN3, IN4 |
| D9, D10 | Button light +, buzzer + (other wire of each to GND) |
| A0, GND | Voltage sensor: cut the plug off its cable, blue to A0, black to GND, red not used. Leave its input GND screw empty |

Leave all four yellow jumpers on the relay board on **H**. Its PWR light is always on.

### Test it in four stages

Do stages 1 to 3 on the table, with no water. From stage 2 on, plug the brick in before the USB cable, and pull the USB cable out first.

| Stage | Add | Do | Must see |
|---|---|---|---|
| 1 | USB only: Uno, shield, button, float, buzzer, probe, voltage sensor with nothing in its input | Load the code, open the Serial Monitor at 9600. Hold the button. Lift the float. Warm the probe | The light flickers. `float_up` goes to 1. The temperature rises. `lid_closed` stays 0 |
| 2 | Unplug. Fuse, connectors, lid switches, master relay, sensor input. **Leave the Uno's VIN wire out of its screw** | Plug in the brick. The loose VIN wire must read +12 V against the Uno's GND screw. Unplug, screw it into VIN, plug in again. Press both lid switches, then let go of one | The relay clicks and `lid_closed` reads 1. Letting go of **either** one turns both off |
| 3 | Unplug. Relay board, no motors | Probe in a mug of 45 to 55 °C water. Hold both lid switches down with a clamp, tape the float up, tap START. LED1 stays on for 4 minutes. Then move the float by hand: down when LED2 lights, up while LED3 is lit, down when LED2 lights again | LED1 to LED4 are all off before START. Then they light in the order 1, 2, 3, 1, 2, 4, one at a time. Hold START for 3 seconds to stop: with the float down, LED2 lights for 30 seconds, then all go off |
| 4 | Unplug. **Take the clamp off the lid switches.** Everything in place in the machine, motors connected | An adult pours 5 L of 45 to 50 °C water into the tub and 5 L into the jug, puts the lid on and taps START. While each LED is lit, lift one end of the lid a little, shut it, and tap START again. Use the other end next time | Each motor runs only with its own LED, and stops at once when either end of the lid lifts |

If an LED is lit when nothing is running, stop and find out why before you connect a motor.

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

1. Scrape the plates. Load the dirty rack. An adult puts the knives in, **blade down**. Carry the rack level and lower it in. **Check that every rim has dropped into its notch and every plate and bowl leans towards the pump end.** One that stands nearly upright or leans back is not in its notch and will not get washed.
2. Run the tap until it is fully hot. Fill the jug with 5 L **first**.
3. Fill the tub **last**, up to your 5 L mark (you make it in week 4) with any big pot, add 1 teaspoon of dishwasher powder, put the lid on and press START straight away. The water cools quickly on the cold rack.
4. When the light goes long on, long off, lift the rack out. It is now the clean rack. You can take it out early, but cups will still be wet inside.
5. Leave the lid off so the tub dries. Rinse the mesh every day.

Kettle water is for an adult only: at most 0.75 L in the tub and 0.75 L in the jug, always added to tap water that is already there.

## Eight-week plan

Each week has one test. Do not go on until it passes.

| Week | Build | Pass if |
|---|---|---|
| **1** | **Riskiest question: do low-pressure jets clean a plate, and does the pump start on this brick?** Make the plywood base with its four feet and set the tub on it, with the pump in the low back corner. Find the brick's + and - pairs as in [Wiring](#wiring). Join both + wires to the fuse holder, the fuse holder to the pump's + wire, and both - wires to the pump's black wire. Pour in 5 L. Put pipes B2 and B3 in two tees at their real spacing (64 mm). Drill only the four holes for plate 1 (`pipe-holes.csv`). Leave a third tee arm open into the tub, and part-block it until a jet pointed straight up rises about 0.8 m: that matches the real pressure. Stand a plate over a 110 mm gap between two boards, 90 mm above the floor, leaning 10°. Smear it with egg, ketchup and butter and spray for 4 minutes at 40 °C with the tub's lid laid on top. Pull the plug before you lift the lid | Pump starts 20 times out of 20, and the eating side is clean to a dry finger. Expect the odd missed patch: these jets cover about 75 to 80% directly. If food stays where a jet does hit, stop and fix that before buying anything else. If the pump fails to start even once, swap the brick for the 15 A one in the parts list, keep the 7.5 A fuse, and repeat the 20 starts |
| 2 | Measure the real dishes and tub. If a size differs from the top of `geometry.py`, correct it and run `choose.py`, `parts.py` (it must say "no collisions") and `draw.py`. If nothing differs, run nothing. Print the templates. Saw the empty 100 mm strip off the back edge of both cutting boards: that is your scrap. **Test on it, in a two-layer stack:** five pins through both layers, one plate notch and **two** bowl notches 46 mm apart with their pins, and one cutlery slot. Dry one wet plate and one wet cup with the fan, and note the minutes until a tissue stays dry inside the cup | Pins hold with a firm pull in both layers; if not, use the 7/64 in bit. The plate leans forward by itself on a level table and the bowls lean at least 11°. None leaves its notch when you shake the board and tip it 30°. A real fork, knife and spoon slide in and out. You know how long a cup takes to dry |
| 3 | Drill both boards, saw them, assemble rack 1 | All 36 pieces sit in their places. Lift the loaded rack by both ropes: nothing slips, and the gap at the pump end (110 to 113 mm) changes by less than 3 mm. If it changes more, bolt a spare strip across the pump end, on top of the boards |
| 4 | Pipe frame, tub with its wall holes, tray and blocks. Keep the tub's own lid on, still uncut, and look through the sides. Time each small pump with its real hose: it must move 5 L in under 50 seconds. Measure 5 L into the tub with the rack in and **mark the water line** on the clear wall at the pump corner. Run the pump from the brick with that water and all dishes loaded, for 10 minutes. Then pour 5 L of hot tap water over the cold rack and read the thermometer. Last, an adult runs the pump for 10 minutes with the hottest water you will ever use. **There is no lid switch yet, so pull the plug before lifting the lid** | No drop in the tray, every jet hits its dish (look at cutlery and cup rims first), the pump does not gulp air, and the jets never stop in the hot run. The pipes drain empty when the pump stops. If it gulps, use 6 L. If the hot water reads below 43 °C, lower `min_start_c` or add kettle water |
| 5 | Cut the lid and fit the bins, fan and lid switches. Wire the box and go through the [four test stages](#test-it-in-four-stages) | All four stages pass, and all 5 fault codes appear when you cause them |
| 6 | Everything together. Cold cycles, then hot with detergent. Pull the plug mid-cycle. Watch both 3 mm hose holes and look for kinks in the hoses when hot. Start the pump 20 times | Three full cycles with no water outside the tub. The button light never goes out when the pump starts |
| 7 | Assemble rack 2. Real dinners at your own home. Tune the wash and dry times in `cycle.h` | Five dinners in a row clean, cup rims and cutlery included, and dry |
| 8 | Beta test at your family's house | They use it for a week without calling you |

**Week 1 is trip 1 of the shopping lists in [PARTS.md](PARTS.md): about $260 plus tools and shipping. It answers the question that could sink the project.** Everything it buys stays in the machine.

**If a bowl hops out of its notch in week 2,** add two short pins per bowl, 27 mm long, 30 mm behind that bowl's tall pins and 9 mm in from the notched edge. There is room for them.

**What to write down in the beta:** food left on which piece, which pieces are still wet at the end, time to dry, noise complaints, and every blink code.
