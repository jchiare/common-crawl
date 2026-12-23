"""parts.py - every hole in every part you drill, worked out from geometry.py.
   python3 design/parts.py    prints the tables and checks that nothing collides"""
import numpy as np, geometry as G
from geometry import P
from run import all_holes

ZT, T = P['board_top'], P['board_t']
XS = lambda k: [P[f'{k}_x0'] + i*P[f'{k}_pitch'] for i in range(6)]
# Every plate and bowl rim drops into a pair of half-round notches, so its foot cannot slide. The pins only stop it tipping.
# The bowls need seven pairs: each bowl leans back on the pins of the next one.
UP = P['pin_L']-T
PINS = [(x-16, s*92, UP, 'plate') for x in XS('plate') for s in (-1, 1)] \
     + [(x-16, s*71, UP, 'bowl') for x in XS('bowl')+[XS('bowl')[-1]+P['bowl_pitch']] for s in (-1, 1)] \
     + [(x+24*np.cos(a), P['cup_y']+24*np.sin(a), UP, 'cup') for x in XS('cup') for a in np.radians((90, 210, 330))]
NOTCHES = [x+P[k+'_notch'] for k in ('plate', 'bowl') for x in XS(k)]    # x of each 13/32 in notch, drilled on the saw line between A and B
CUP_HOLES = [(x, P['cup_y']) for x in XS('cup')]                       # 1-1/2 in hole saw
LEGS = [(-180, -100), (180, -100), (-180, 80), (180, 80)]
TIE_W = 20
TIES = [(-34, -97, 158), (261, -97, 158)]                              # two cross ties under the boards: centre x, from y, to y
TIE_BOLTS = [(x, y) for x in (-34, 261) for y in (-80, 80)]            # one through each board
ROPES = [(-251, -92), (-251, 80), (261, -112)]                         # 1/4 in holes for the lifting ropes
CUT_BOLTS = [(x, y) for x, _, _ in TIES for y in (118, 150)]           # bar C + spacer + tie + offcut + bar D, 5 in bolts
SLOT_U, SLOT_D = (-7.3, 0, 7.3), 7.94                                  # each cutlery slot is three overlapping 5/16 in holes
CUT_X = G.cut_xs()
CUT_ORDER = ['spoon', 'knife', 'fork']
BAR_X = (-86, 270)
# Where each part lies on the 610 x 457 cutting board: name, x, y, length, width (from the front left corner). A and B share one saw line, with the notches on it.
LAYOUT = [('A', 0, 0, 535, 127), ('B', 0, 127, 535, 50), ('C', 0, 180, 356, 50), ('D', 0, 233, 356, 50), ('floor strip', 359, 180, 250, 50), ('spare', 359, 233, 250, 50),
          ('tie', 0, 286, 255, 20), ('tie', 258, 286, 255, 20), ('rail', 0, 309, 200, 26), ('rail', 203, 309, 200, 26), ('cutlery floor', 0, 338, 356, 12)]
def board_holes():
    """[(x, y, diameter, label)] in cutting-board coordinates: everything drilled before the board is sawn up."""
    X = -P['rack_x0']; on = lambda y: y-P['boardA'][0] if y < 0 else 127+y-P['boardB'][0]
    H = [(x+X, on(y), 3.2, w) for x, y, _, w in PINS] + [(x+X, on(y), 38, 'cup hole') for x, y in CUP_HOLES] + [(x+X, 127, P['notch_d'], 'notch') for x in NOTCHES]
    H += [(x+X, on(y), 6.4, w) for q, w in ((LEGS, 'leg bolt'), (TIE_BOLTS, 'tie bolt'), (ROPES, 'rope hole')) for x, y in q]
    for y0 in (180, 233):
        H += [(x-BAR_X[0]+u*.5, y0+25+u*.866, SLOT_D, CUT_ORDER[k % 3]+' slot') for k, x in enumerate(CUT_X) for u in SLOT_U] + [(x-BAR_X[0], y0+y-P['cutlery_bar'][0], 6.4, 'long bolt') for x, y in CUT_BOLTS]
    return H

def pipe_table():
    """{pipe: [(mm from the closed/cap end mark, angle, drill, washes)]}"""
    t = {}
    for pipe, x, a, d, w in all_holes(): t.setdefault(pipe, []).append((x, a, d, w))
    return t

def seg_gap(o, d, q, z0, z1, L):
    """Closest distance between a jet line and a vertical pin."""
    s = np.linspace(0, L, 400); p = o + s[:, None]*d
    dz = np.maximum(0, np.maximum(z0-p[:, 2], p[:, 2]-z1))
    return np.sqrt((p[:, 0]-q[0])**2 + (p[:, 1]-q[1])**2 + dz**2).min()

def cloud(pc):
    u = np.linspace(0, 1, 6); B = [(a, b*(1-a)) for a in u for b in u]
    T = np.vstack([s[2] for s in pc.sides.values()])
    return np.vstack([T[:, 0]*(1-a-b)+T[:, 1]*a+T[:, 2]*b for a, b in B])

def checks():
    bad = []; pcs = G.all_pieces(); C = {q.name: cloud(q) for q in pcs}
    allp = np.vstack(list(C.values()))
    # ties against every dish, and against the floor jets
    for k, (x, y0, y1) in enumerate(TIES):
        z0, z1 = ZT-2*T, ZT-T
        m = (abs(allp[:, 0]-x) < TIE_W/2+1) & (allp[:, 2] > z0-1) & (allp[:, 2] < z1+1) & (allp[:, 1] > y0-1) & (allp[:, 1] < y1+1)
        if m.any(): bad.append(f'tie {k+1} touches a dish at x {allp[m][:,0].min():.0f}..{allp[m][:,0].max():.0f}, y {allp[m][:,1].min():.0f}..{allp[m][:,1].max():.0f}')
        n = [h for h in all_holes() if h[0][0] == 'B' and abs(h[1]-x) < TIE_W/2+4]
        if n: bad.append(f'tie {k+1} blocks jets {n}')
    # lowering the loaded rack past the pipe frame: everything that moves against everything that stays
    fit = 14.5                                                     # half the outside of a 3/4 in fitting
    cup = P['cup_max']/2
    for x, y in CUP_HOLES:
        g = y-cup-(P['F_y']+P['pipe_od']/2); e = y-cup-(P['F_y']+fit) if x-cup < -262+32 else 99
        if min(g, e) < 3: bad.append(f'cup at x={x} passes pipe F with only {min(g, e):.1f} mm')
    r = P['R_y']-P['pipe_od']/2-max(P['cutlery_bar'][1], allp[:, 1].max())
    if r < 3: bad.append(f'cutlery passes pipe R with only {r:.1f} mm')
    print(f'  rack lifts out past pipe F with {min(P["cup_y"]-cup-P["F_y"]-fit, 99):.1f} mm at the elbow, pipe R with {r:.1f} mm')
    for x, y in TIE_BOLTS+CUT_BOLTS+LEGS:
        for by in P['B_ys']:                                       # bolt ends hang to about z 53
            if abs(y-by) < 3.2+(fit if x < -200 else 8)+1 and x > -250 and x < 268 and (x, y) not in LEGS: bad.append(f'bolt {x},{y} sits over pipe y={by}')
    for lx, ly in LEGS:
        for by in P['B_ys']:
            if abs(ly-by) < 11.1+8+1: bad.append(f'leg {lx},{ly} hits pipe y={by}')
    # pins against dishes other than their own touch point
    worst = {}
    for x, y, h, w in PINS:
        for n, c in C.items():
            m = (c[:, 2] > ZT) & (c[:, 2] < ZT+h)
            if m.any():
                g = np.hypot(c[m][:, 0]-x, c[m][:, 1]-y).min()-1.6
                k = (w, n.rstrip('0123456789')); worst[k] = min(worst.get(k, 9e9), g)
    bad += [f'pin "{k[0]}" presses into a {k[1]}: {g:.1f} mm' for k, g in worst.items() if g < -1]     # a leaning dish touches its pin, and the meshes are good to about 1 mm
    for k, g in sorted(worst.items(), key=lambda t: t[1])[:8]: print(f'  pin "{k[0]}" to nearest {k[1]}: {g:.1f} mm')
    # holes in boards A and B against each other
    H = [(x, y, 1.6, w) for x, y, _, w in PINS] + [(x, y, 19, 'cup hole') for x, y in CUP_HOLES] + [(x, y, 3.2, 'leg bolt') for x, y in LEGS] \
      + [(x, y, 3.2, 'tie bolt') for x, y in TIE_BOLTS] + [(x, y, 3.2, 'rope hole') for x, y in ROPES] \
      + [(x, y, 5.2, 'notch') for x in NOTCHES for y in (P['gapA'], P['gapB'])]
    for i, a in enumerate(H):
        for b in H[i+1:]:
            g = np.hypot(a[0]-b[0], a[1]-b[1])-a[2]-b[2]
            if g < 3: bad.append(f'{a[3]} ({a[0]:.0f},{a[1]:.0f}) only {g:.1f} mm from {b[3]} ({b[0]:.0f},{b[1]:.0f})')
        for (y0, y1) in (P['boardA'], P['boardB']):
            if a[3] != 'notch' and y0 < a[1] < y1 and min(a[1]-y0, y1-a[1], a[0]-P['rack_x0'], P['rack_x1']-a[0])-a[2] < 4: bad.append(f'{a[3]} {a[:2]} close to edge')
    # leg caps (28 mm) against ties
    for lx, ly in LEGS:
        for x, _, _ in TIES:
            if abs(lx-x) < 14+TIE_W/2: bad.append(f'leg {lx} hits tie {x}')
    # bolt heads / dishes above the board: anything lower than 8 mm over a bolt?
    for x, y, r, w in H:
        if 'bolt' in w:
            m = (np.hypot(allp[:, 0]-x, allp[:, 1]-y) < 9) & (allp[:, 2] > ZT-1) & (allp[:, 2] < ZT+8)
            if m.any(): bad.append(f'{w} head at {x},{y} touches a dish')
    # jets against pins, up to where each jet lands
    import jets as J; S = J.Scene(); near = 0    # speeds in m/s: floor pipes, top pipes
    for pipe, x, a, d, w in all_holes():
        o, dv = S.nozzle(pipe, x, a); h = S.cast(o, dv, 4.1 if pipe[0] == 'B' else 3.5)
        if h is None: bad.append(f'jet {pipe} {x} misses'); continue
        for q in PINS:
            g = seg_gap(o, dv, q, ZT, ZT+q[2], h[3])
            if g < 1.6+d/2+.7: near += 1; print(f'  jet {pipe} x={x:.0f} angle {a} for {w} clips pin "{q[3]}" at ({q[0]:.0f},{q[1]:.0f}), gap {g:.1f}')
    print(f'  {near} jets clip a pin'); return bad

if __name__ == '__main__':
    b = checks(); print('PROBLEMS:' if b else 'no collisions', *b, sep='\n  ')
    print(len(PINS), 'pins,', round(sum(p[2]+T for p in PINS)/1000, 2), 'm of rod per rack')
