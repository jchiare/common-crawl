# Design

## 1. Questions I answered for you

| Question | My answer |
|---|---|
| Country, water and power? | USA. Hot tap about 49 °C (120 °F). Kitchen outlet with GFCI |
| How big can it be? | 664 x 492 mm, about 450 mm tall with the lid boxes. Fits a 25 in deep counter but is a tight fit under wall cabinets |
| Are two full units achievable? | Yes, for about $850 to $900. Not worth it: the second rack gives most of the benefit for about $45 |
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

**Poured-in water, not a tap connection.** The machine can never hold more than the 10 L you give it, and the leak tray holds 16 L. A stuck valve cannot flood the kitchen because there is no valve.

**Dirty sides look down.** Plates lean 8° and bowls 20°, so the five floor pipes' jets hit the eating side and dirty water falls off. My first layout leaned them the other way, and the jets could reach only a third of some plates.

**125 drilled holes in plain pipe.** Each hole goes straight in at a set place and angle, so a drill and a paper template are enough. I rejected spray arms (they need spinning seals) and bought nozzles (about $2 each).

**Dishes straddle a gap in the rack.** Round things roll. A plate or bowl sitting across a 110 mm gap between two boards cannot, and the gap lets the jets through. Two tall pins hold the lean and two short pins stop it kicking back.

**One relay cuts all motor power when the lid is off.** It is wired straight to the lid switches, so it works even if the software crashes. A lid sensor that only told the Arduino would not be a real interlock.

**No heater.** A useful one needs about 785 W, or 65 A at 12 V. It is the biggest limit on speed and I left it out on purpose.

**A quiet PC fan, not a bilge blower.** The blower costs $27 more, is loud, and in the simulator saves only 12 minutes of about an hour.

**One button, one light.** Solid means running, slow blink means clean, fast blink means the lid is open, and 1 to 5 blinks means a fault.

## 3. The math

Run `python3 design/checks.py` and `python3 design/run.py 24` to see these numbers worked out.

### Water: 10 L per cycle

5 L to wash and 5 L to rinse. About 1.4 L hangs in the pipes and on the dishes while spraying, which leaves 3.6 L in the tub, 49 mm deep at the pump. That is why the tub tips 5°: on a level floor the same water would be 16 mm deep and the pump would suck air. Before the rinse, 0.4 L of wash water is left behind, so 7% of the detergent and soil carries over.

### Temperature: hot tap water is just enough, no heater

The cold dishes, rack and tub soak up heat before the wash really starts.

| You pour in | Wash starts at | After 4 minutes | Rinse |
|---|---|---|---|
| 5 L of 49 °C tap water | 39 °C | 38 °C | 44 °C |
| 4.25 L tap + 0.75 L just-boiled (adult only) | 44 °C | 42 °C | 50 °C |

38 °C is hand-washing temperature. It is fine for fresh food with dishwasher detergent, but weak on solid animal fat, which melts at about 40 to 45 °C. The food code for hand washing in restaurants asks for 43 °C. Use the kettle top-up for greasy meals. The firmware refuses water below 45 °C or above 62 °C.

### Pump and jets: low pressure, lots of water

| | |
|---|---|
| Flow | 37.7 L/min, so the 5 L goes round about 7 times a minute |
| Pressure at each hole | 7.9 kPa (1.1 psi), jet speed 4 m/s |
| 84 holes of 1/16 in (plates, bowls, cup backs) | 0.30 L/min each, each cleans a circle about 23 mm wide |
| 35 holes of 3/64 in (cutlery) | 0.17 L/min each, 15 mm wide |
| 6 holes of 1/8 in (inside the cups) | 1.18 L/min each, 65 mm wide |

The pump curve is the maker's. The 0.6 m of pipe loss is my estimate. If I am wrong by half or double, the flow is 41 or 34 L/min, so the design is not sensitive to it.

### Jet coverage

This counts only the spot each jet hits and the water running down from it. Splash and drips count as nothing. "Sloppy build" is the average of 24 random builds with holes off by up to 2 mm and 5° and dishes off by 2 mm.

| Surface | Perfect build | Sloppy build |
|---|---|---|
| Plate, eating side | 82% | 77% |
| Plate, back | 53% | 52% |
| Bowl, inside | 85% | 76% |
| Bowl, outside | 69% | 71% |
| Cup, inside | 100% | 96% |
| Cup, outside | 29% | 27% |
| Cutlery, one face | 81% | 60% |
| Cutlery, other face | 95% | 83% |

**So the answer to "does a jet reach every surface?" is no.** The dirty sides are mostly covered. The backs, which mostly carry splashes, need help from the water bouncing around the tub. One spoon (slot 1) gets no direct jet on one face, because plate 6 hides it. Every other piece is hit on both sides.

### Drying: about an hour

About 62 g of water stays on the dishes (50 g per m², a guess), and about as much again on the rack and tub. The warm dishes evaporate about 25 g by themselves. Room air has to do the rest.

| Simulator case | 95% dry after START |
|---|---|
| As designed | 58 min |
| Dishes drain well (what rinse aid might do) | 27 min |
| Dry winter kitchen, 30% humidity | 42 min |
| Humid kitchen, 70% | 97 min |
| Bilge blower instead of the PC fan | 46 min |
| Blower plus a 1000 W mains heater (not allowed here) | 22 min |

Even a mains heater misses 15 minutes in this tub.

## 4. My review of my own design

| Found | Fixed how |
|---|---|
| Lid open while the pump runs: 49 °C spray and splashes | Two lid switches in series cut the master relay. Tested in the simulator for every step |
| A child could hold one lid switch down | The second switch is at the other end of the lid |
| Drain hose could siphon the tub empty, or siphon sink water back in | 3 mm hole at the top of the drain hose, and it hangs above the sink water, never in it |
| Rinse pump could siphon by itself | Its hose ends in the air above the water, with the same small hole |
| Water still in the tub when the rinse is added | The rinse never starts until the float says the tub is empty. Even if everything fails, 10 L fills only 78 mm of a 308 mm tub |
| A leak pumps itself empty onto the counter | Tray holds 16 L. The float drops, the spray stops, and the drain pump sends the rest to the sink |
| Scalding | Water over 62 °C is refused. Never pour kettle water with children near |
| Sharp knives | Blade down in the slots. An adult loads them |
| Pump starting could trip the power brick | 8.5 A brick, one motor at a time. **Test this in week 1** |
| Small holes clog | Mesh fence round the pumps. Every pipe has a pull-off end cap |
| Vertical pipes hit the cups; fittings overlapped | Moved the pipes and the tub centre line, then checked every part for collisions |
| Mouldy hoses and water left in the corner | About 0.1 to 0.2 L stays behind. Leave the lid off after unloading, and wipe the corner weekly |
| Tub knocked off the counter | About 20 kg when full, on a non-slip tray, pushed back from the edge |

**Known gap:** the machine does not notice a dead wash pump or fan. It will say CLEAN. You will hear and see it through the clear tub, so look at the dishes.

## 5. What I could not verify

1. **That it gets dishes clean.** Coverage is a calculation. Week 1 tests it.
2. **Drying time.** It could be 25 minutes or 2 hours. Weigh the dishes to find out.
3. **The pump starting on this power brick.** I found no starting-current figure for it.
4. **Hot, soapy water in a bilge pump.** An older data sheet allows 200 °F, but it is not a food-contact part, and neither is the bilge hose. The final rinse goes through them too, so replace the hose with food-grade tube if you find the size.
5. **How well the tub lid seals against spray**, and whether the tub stays stiff at 50 °C. It is sold for storage.
6. **The tub's taper and corner curves**, the cup's base width, and cutlery thickness. Measure yours first.
7. **Whether pins pressed into plastic board stay tight.** Test five before drilling 132.
8. **Whether the pump sucks air** at 49 mm deep.
9. **About half of the prices.** The parts list says which.
