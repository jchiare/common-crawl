# Design

## 1. Questions I answered for you

| Question | My answer |
|---|---|
| Country, water and power? | USA. Hot tap about 49 °C (120 °F). Kitchen outlet with GFCI |
| How big can it be? | About 1200 x 510 mm of counter: the 1016 x 508 mm leak tray plus the electronics box beside it. It is about 480 mm tall, plus clear space above to lift the rack out. It does not fit under standard 18 in wall cabinets |
| Are two full units achievable? | Yes, for about $1000 in machine parts and twice the counter. Not worth it: the second rack gives most of the benefit for about $45 plus a second set of dishes |
| Which dishes? | Corelle 8.5 in plates and 18 oz bowls, 10 oz steel cups, Acopa Edgewood cutlery |
| How dirty? | Scraped, eaten from within the hour. No baked-on food, no pans |
| Which detergent? | Powder or gel for automatic dishwashers, about 1 teaspoon. Never hand soap (foam) or pods (too strong for 5 L) |
| Rinse aid? | Not by default. It would speed drying a lot, so it is a beta-test option |
| Does it sanitise? | No. It cleans, like hand washing. Sanitising needs about 66 °C or more |
| Who may use it? | An adult fills it and presses START. Children may load the rack, except knives |
| Can it run unattended? | Stay in the room for the 8 wet minutes. The fan can run alone |
| How loud? | One bilge pump and one PC fan. Not measured |

## 2. The main choices

**A storage tub with loose pumps inside, and no holes below the water line.** Drilled holes are where home-built machines leak, so there are none. I rejected a sealed box with pumps outside, because it needs at least four watertight fittings.

**Poured-in water, not a tap connection.** The machine can never hold more than the 10 L you give it, and the leak tray holds about 15 L. A stuck valve cannot flood the kitchen because there is no valve.

**Dirty sides look down.** Plates lean about 10° and bowls about 16°, so the floor pipes' jets hit the eating side and dirty water falls off. My first layout leaned them the other way, and the jets could reach only a third of some plates.

**One bilge pump that sits in the water.** It moves 38 L/min for $59, needs no outside plumbing, and runs on 12 V. I rejected small diaphragm pumps: they have more pressure but move too little water to rinse 36 pieces at once.

**119 drilled holes in plain pipe.** Each hole goes straight in at a set place and angle, so a drill, two bit sizes and a paper template are enough. I rejected spray arms (they need spinning seals) and bought nozzles (about $2 each).

**Dishes straddle a gap in the rack.** Round things roll. A plate or bowl sitting across a 110 mm gap between two boards cannot, and the gap lets the jets through. I rejected a solid board with cut slots, because it would block the floor jets. Each rim drops into a pair of notches in the board edges, so its foot cannot slide, and tall pins hold the lean. My first version did that with 78 pins in five lengths. The notches need 44 pins, all the same.

**One relay cuts all motor power when the lid is off.** It is wired straight to the lid switches, so it works even if the software crashes. The Arduino reads the same switches separately, so if that relay ever welds shut the software still stops the motors. I tried to drop the relay and run the motors through the lid switches, but that switch type is rated for only 2.5 A of motor load and the pump draws 3.7 A. I rejected a lid sensor that only told the Arduino.

**No heater.** A useful one needs about 785 W, or 65 A at 12 V. It is the biggest limit on speed and I left it out on purpose.

**A quiet PC fan, not a bilge blower.** The blower costs about $23 more, is loud, and in the simulator saves only about 10 minutes for plates and 15 for cups.

**One button, one light.** Solid means running, long on and long off means clean, fast blink means the lid is open, and 1 to 5 short blinks means a fault. I rejected a screen: more to wire, nothing more to do.

## 3. The math

Run `python3 design/checks.py` and `python3 design/run.py 48` to see these numbers worked out.

### Water: 10 L per cycle

5 L to wash and 5 L to rinse. About 1.4 L hangs in the pipes and on the dishes while spraying, which leaves 3.6 L in the tub. That is 49 mm deep in the low corner and about 33 mm at the wash pump. That is why the tub tips 5°: on a level floor the same water would be 16 mm deep and the pump would suck air. If it still gulps in week 4, use 6 L. Before the rinse, 0.4 L of wash water is left behind, so 7% of the detergent and soil carries over.

### Temperature: hot tap water is just enough, no heater

The cold dishes, rack and tub soak up heat before the wash really starts.

| You pour in | Wash starts at | After 4 minutes | Rinse |
|---|---|---|---|
| 5 L of 49 °C tap water | 39 °C | 38 °C | 44 °C |
| 4.25 L tap + 0.75 L just-boiled (adult only) | 44 °C | 42 °C | 50 °C |

38 °C is hand-washing temperature. It is fine for fresh food with dishwasher detergent, but weak on solid animal fat, which melts at about 40 to 45 °C. The food code for hand washing in restaurants asks for 43 °C. Use the kettle top-up for greasy meals. The firmware refuses water below 42 °C or above 60 °C. I first set 45 °C, but 49 °C tap water reads only about 45 °C once it has run over the cold rack, so good fills would have been refused.

### Pump and jets: low pressure, lots of water

| | |
|---|---|
| Flow | 38.7 L/min, so the 5 L goes round nearly 8 times a minute |
| Pressure, three floor pipes | 8.3 kPa (1.2 psi), jet speed 4.1 m/s |
| Pressure, two top pipes (231 mm higher) | 6.0 kPa (0.9 psi), jet speed 3.5 m/s |
| 113 holes of 1/16 in (plates, bowls, cutlery, cup outsides) | 0.26 to 0.30 L/min each, each cleans a circle 21 to 24 mm wide |
| 6 holes of 1/8 in (inside the cups) | 1.21 L/min each, 67 mm wide |

The pump curve is the maker's own, measured at 12 V. The 0.6 m of pipe loss is my estimate. If the real loss is half or double that, the flow is 42 or 34 L/min and the pressures shift by 1 to 2 kPa, so the design is not very sensitive to it.

### Jet coverage

The jets are traced as curves, because a slow jet crossing the whole tub sags about 40 mm. This counts only the spot each jet hits and the water running down from it. Splash and drips count as nothing. "Sloppy build" is the average of 48 random builds with holes off by up to 2 mm and 5° and dishes off by 2 mm.

| Surface | Perfect build | Sloppy build |
|---|---|---|
| Plate, eating side | 79% | 72% |
| Plate, back | 52% | 51% |
| Bowl, inside | 90% | 76% |
| Bowl, outside | 76% | 69% |
| Cup, inside | 100% | 94% |
| Cup, outside | 22% | 23% |
| Cutlery, one face | 86% | 77% |
| Cutlery, other face | 99% | 94% |

**So the answer to "does a jet reach every surface?" is no.** The eating sides are mostly covered. The backs, which mostly carry splashes, need help from water bouncing around the tub. The weak spots are cup rims and a few pieces of cutlery: in a perfect build one spoon gets no direct jet on one face, because plate 6 hides it, and drilling errors may add a few more. Check those first in weeks 4 and 7.

### Drying: 25 minutes for cutlery, 75 for cups

About 62 g of water stays on the dishes (50 g per m², a guess), and about as much again on the rack and tub. The warm dishes evaporate about 25 g by themselves. Room air has to do the rest. Cups are last: they are upside down, with little air moving inside, and thin steel holds little heat.

Minutes after START until 95% dry (`sim/out/test_cycle dry`, after `python3 sim/build.py`):

| Simulator case | Cutlery | Plates | Bowls | Cups |
|---|---|---|---|---|
| **As designed** | 24 | 40 | 48 | 75 |
| Dishes drain well (what rinse aid might do) | 12 | 17 | 20 | 37 |
| Dry winter kitchen, 30% humidity | 19 | 30 | 35 | 54 |
| Humid kitchen, 70% | 37 | 65 | 79 | 125 |
| Bilge blower instead of the PC fan | 20 | 32 | 38 | 60 |
| Blower plus a 1000 W mains heater (not allowed here) | 12 | 16 | 18 | 26 |

Drying in 7 minutes would need about 220 W reaching the dishes with nothing lost, and in practice far more. Even the mains heater misses 15 minutes in this tub. The fan runs for 75 minutes, so CLEAN comes on about 83 minutes after START. If you need the cups sooner, wipe them.

## 4. My review of my own design

I reviewed it myself, then had it checked independently in five rounds on the geometry, wiring, firmware, physics and documents. They found several faults that would have stopped the build.

| Found | Fixed how |
|---|---|
| **Pipe templates were mirror-imaged.** Two pipes would have sprayed the tub walls | Redrawn, print side out, with the edges and pipe end marked. The build steps check one hole first |
| **I ignored gravity.** Spoon and fork jets fell short and hit the bowls | Jets are now traced as curves and every hole was aimed again |
| **Rack ties ran through three cutlery slots, and bolts sat on a pipe** | Slots and ties moved. The collision check now covers ties, bolts, and lifting the rack past the pipes |
| **The relay board I picked works the opposite way round** to my first wiring. Every motor would have run at power-on | Rewired and code flipped. The relays are now off while the Uno starts |
| **Lift the rack out before the fan ends, load dirty dishes, press START: they were only dried, then called CLEAN** | Water in the tub during drying now means a new load. Tested |
| Lid open while the pump runs: hot spray | Two lid switches in series cut the master relay. Tested in every step |
| Master relay welds shut | The Uno reads the switches before the relay, and stops the motors itself. Tested |
| A child could hold one lid switch down | The second switch is at the other end of the lid |
| Hoses over the rim would prop the lid open and let spray out | They go through snug holes just under the rim |
| Drain hose could siphon the tub empty, or siphon sink water back in | 3 mm hole in the hose, inside the tub, facing down. The end hangs above the sink water |
| Rinse pump could siphon by itself | Same small hole, and the hose ends in the air above the water |
| Water still in the tub when the rinse is added | The rinse waits until the float says the tub is empty. Even if everything fails, 10 L fills only 78 mm of a 308 mm tub |
| A leak | The spray stops, the drain pump sends the rest to the sink, and the tray holds about 15 L on a level counter |
| Scalding, and pumps rated only to 60 °C | Water over 60 °C is refused, in the tub at the start and after the jug is pumped in. Never pour kettle water with children near |
| Sharp knives | Blade down in the slots. An adult loads them |
| Tub sliding off its sloping base | Stop blocks on the two low sides |
| **The bowls' jets were aimed for a 20° lean, but pins alone hold a bowl near 17°**, where they cover less | Notches fix where each rim stands, and the bowl jets were aimed again for that |
| **The brick's cable has two + and two - wires**, and my wiring had no place for the extra pair | Two more connector places, and a check with the multimeter first |
| Pump leads too short to reach the box, with no way to join them | Box moved to the pump end. Joints at the tub, above the leak tray |
| Pump starting could trip the power brick | 8.5 A brick, one motor at a time. **Test this in week 1**. If it trips, use the 15 A version of the same brick |
| Too little water: the pump gulps air, washes badly, and says CLEAN | The float now drops at 1.5 L, before the pump runs dry, and gives 3 blinks. Tested |
| **Dishes swapped during a pause or after a fault could still be called CLEAN** | If the lid was off for more than a minute mid-cycle, START only empties the tub, and you wash again. 2000 random sequences, with leaks and faults mixed in, gave no false CLEAN. A swap done in under a minute is not caught |
| A child taps START during a leak pump-out, which stopped it | The tap is ignored until the pump-out is done. Tested |
| **Cutlery sat 6 mm lower than its jets were aimed**, because of a wrong spacer length | The foot bar now hangs from an offcut of the same board, so there is no length to get wrong |
| The pump's one-way valve keeps dirty water in the pipes | Take the valve out |
| Small holes clog | Mesh fence round the pumps. Every pipe has a pull-off end cap |
| Mouldy hoses and water left in the corner | About 0.1 to 0.2 L stays behind. Leave the lid off after unloading, and wipe the corner weekly |

**Known gaps.** The machine does not notice a dead wash pump or fan, and will say CLEAN. A float that sticks down after the wash has started looks like an empty tub, so it can also say CLEAN with rinse water left in. Look through the clear tub, and look at the dishes.

## 5. What I could not verify

1. **That it gets dishes clean.** Coverage is a calculation. Week 1 tests it.
2. **Drying time.** Cups could take 40 minutes or 2 hours. Week 2 times a real cup.
3. **The pump starting on this power brick.** I found no starting-current figure for it. The brick switches off and retries somewhere between 9 and 14 A.
4. **Hot, soapy water in a bilge pump.** The 200 °F figure I first relied on is for the older 27D model. This one, the 27DA, has a heat cut-off with no published temperature, and is sold for fresh or salt water only. Week 4 runs it hot for 10 minutes. It is also not a food-contact part, and neither is the bilge hose. The final rinse goes through them too, so replace the hose with food-grade tube if you find the size.
5. **How well the tub lid seals against spray**, and whether the tub stays stiff at 50 °C. It is sold for storage.
6. **The tub's taper and corner curves**, the cup's base width, and cutlery thickness. Measure yours first.
7. **Whether pins pressed into plastic board stay tight.** Week 2 tests five before you drill the boards.
8. **Whether a plate or bowl stays in its notch.** I worked it out on paper: a bowl stays put when the rack tips 30°, but a lift of 1.5 to 3 mm frees it. A bowl that is not in its notch gets almost no wash. Week 2 tests this on scrap, with a fallback.
9. **Whether the pump sucks air** with about 33 mm of water at it.
10. **How loud it is, and how the relay board behaves.** The seller's manual shows a different board from the one in the photos, so week 5 checks it before any motor is connected.
11. **About half of the prices.** The parts list says which.
