"""checks.py - the arithmetic behind docs/DESIGN.md, one block per question.   python3 design/checks.py"""
import numpy as np
from geometry import P
from jets import jet_flow, jump_radius, operating_point
from run import all_holes, hydraulics
CW = 4186.

def wedge(V):
    """Depth (mm) at the pump corner for V litres in the tilted tub."""
    x, y = np.meshgrid(np.linspace(0, P['tub_L'], 300), np.linspace(0, P['tub_W'], 220))
    rise = x*np.tan(np.radians(P['tilt'])) + y*np.tan(np.radians(P['tilt_y'])); a = P['tub_L']*P['tub_W']/rise.size
    lo, hi = 0, 300
    for _ in range(40):
        m = (lo+hi)/2; lo, hi = (m, hi) if np.maximum(m-rise, 0).sum()*a/1e6 < V else (lo, m)
    return lo

print('1 WATER')
print('  5 L wash + 5 L rinse = 10 L.  Held in pipes, air and on surfaces while spraying: about 1.4 L (guess), so 3.6 L in the tub')
print('  depth at the pump corner:', {v: round(wedge(v)) for v in (.2, .7, 2, 3.6, 5, 10)}, 'mm. Rim is about 300 mm up')
print(f'  carry-over: 0.4 L of wash water left before the rinse -> {0.4/5.4:.0%} of the detergent and soil left in the rinse')

print('2 TEMPERATURE')
heat = dict(plates=6*.244*800, bowls=6*.179*800, cups=6*.073*500, cutlery=600, rack_tub_pipes=7600); C = sum(heat.values())
print('  heat needed per degree, J/K:', {k: round(v) for k, v in heat.items()}, 'total', round(C))
def wash(T, room=21):
    m = 5*CW; t = (m*(T-1) + C*room)/(m+C); return t, t - (7*(t-room)+30)*240/(m+C)
for n, T in (('49 C tap', 49), ('0.75 L of just-boiled water + 4.25 L of 49 C tap', (0.75*95+4.25*49)/5)):
    a, b = wash(T); r = (5*CW*(T-1) + C*(b-2))/(5*CW+C); print(f'  {n}: fill {T:.0f} C -> {a:.1f} C once the cold dishes have warmed up -> {b:.1f} C after 4 min; rinse settles near {r:.1f} C')
print(f'  a heater that lifts 5 L by 9 C in 4 min would need {5*CW*9/240:.0f} W = {5*CW*9/240/12:.0f} A at 12 V')

print('3 PUMP AND JETS')
H = all_holes(); n, q, bar, loss = hydraulics(H)['wash pump']
print(f'  {n} holes, {q:.1f} L/min, {bar*100:.1f} kPa ({bar*14.5:.2f} psi) at the holes, {np.sqrt(2*bar*1e5/988):.1f} m/s, {loss:.2f} m lost in the pipes (my estimate)')
for d in (1.19, 1.59, 3.18): print(f'  {d} mm hole: {jet_flow(d, bar):.2f} L/min, cleans a circle about {2*jump_radius(jet_flow(d, bar)):.0f} mm across; {sum(abs(h[3]-d) < .01 for h in H)} of these')
for k in (.5, 2):
    import jets as J; keep = J.LOSS_M; J.LOSS_M = .65*k; o = operating_point([h[3] for h in H], .03+.23*.5); J.LOSS_M = keep; print(f'  if the pipe loss is {k}x my estimate: {o[0]:.0f} L/min at {o[1]*100:.1f} kPa')

print('4 DRYING')
A = 1.24; film = 50*A; lat = 2430
print(f'  {A} m2 of dish surface x 50 g/m2 (guess) = {film:.0f} g of water, {film*lat/1000:.0f} kJ to evaporate; rack and tub hold about as much again')
stored = sum(v for k, v in heat.items() if k != 'rack_tub_pipes')*(41-20); print(f'  heat stored in the dishes from the rinse: {stored/1000:.0f} kJ, enough for {stored/lat:.0f} g')
print(f'  to dry the dishes alone in 7 min: at least {film*lat/420:.0f} W; with the rack and tub: {2*film*lat/420:.0f} W = {2*film*lat/420/12:.0f} A at 12 V')

print('5 LEAKS AND POWER')
print(f'  tray 1016 x 508 mm holding 16 L; the most water ever in the machine is 10 L')
print(f'  largest current at one moment: wash pump 3.7 A + electronics 0.4 A = 4.1 A of 8.5 A; fuse 7.5 A')
