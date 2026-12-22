"""parts.py - every hole in every part you drill, worked out from geometry.py.
   python3 design/parts.py    prints the tables and checks that nothing collides"""
import numpy as np, geometry as G
from geometry import P
from run import all_holes

ZT, T = P['board_top'], P['board_t']
XS = lambda k: [P[f'{k}_x0'] + i*P[f'{k}_pitch'] for i in range(6)]
# The bowl back pins stand 47 mm up on purpose: shorter ones let a bowl rock upright, out of its jets.
TOE_X = 14                                                             # stops the bowl's rim sliding forward
# Pins: (x, y, length above the board, what for). Offsets come from where a vertical pin first touches the dish.
PINS = [(x-11, s*92, 87, 'plate front') for x in XS('plate') for s in (-1, 1)] \
     + [(x+5.5, s*66, 27, 'plate back') for x in XS('plate') for s in (-1, 1)] \
     + [(x-2, s*66, 87, 'bowl front') for x in XS('bowl') for s in (-1, 1)] \
     + [(x+36, s*66, 47, 'bowl back') for x in XS('bowl') for s in (-1, 1)] \
     + [(x+TOE_X, s*62, 14, 'bowl toe') for x in XS('bowl') for s in (-1, 1)] \
     + [(x+24*np.cos(a), P['cup_y']+24*np.sin(a), P['cup_lift']+P['cup_h']-1, 'cup') for x in XS('cup') for a in np.radians((90, 210, 330))]
CUP_HOLES = [(x, P['cup_y']) for x in XS('cup')]                       # 1-1/2 in hole saw
LEGS = [(-180, -100), (180, -100), (-180, 80), (180, 80)]
TIE_W = 20
TIES = [(-251, -102, 90), (-34, -182, 158), (261, -182, 158)]         # cross ties: centre x, from y, to y. Tie 1 lies ON the boards (the pipe header is under it), 2 and 3 under them
TIE_BOLTS = [(-251, y) for y in (-92, -65, 80)] + [(x, y) for x in (-34, 261) for y in (-120, -75, 80)]     # through board A, A, B
CUT_BOLTS = [(TIES[k][0], y) for k in (1, 2) for y in (118, 150)]       # bar + tie + foot board, 5 in bolts
CUT_X = G.cut_xs()
CUT_ORDER = ['spoon', 'knife', 'fork']
BAR_X = (-86, 270)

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
        z0, z1 = (ZT, ZT+T) if k == 0 else (ZT-2*T, ZT-T)
        m = (abs(allp[:, 0]-x) < TIE_W/2+1) & (allp[:, 2] > z0-1) & (allp[:, 2] < z1+1) & (allp[:, 1] > y0-1) & (allp[:, 1] < y1+1)
        if m.any(): bad.append(f'tie {k+1} touches a dish at x {allp[m][:,0].min():.0f}..{allp[m][:,0].max():.0f}, y {allp[m][:,1].min():.0f}..{allp[m][:,1].max():.0f}')
        n = [h for h in all_holes() if h[0][0] == 'B' and k and abs(h[1]-x) < TIE_W/2+4]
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
    for k, g in sorted(worst.items(), key=lambda t: t[1])[:8]: print(f'  pin "{k[0]}" to nearest {k[1]}: {g:.1f} mm')
    # holes in boards A and B against each other
    H = [(x, y, 1.6, w) for x, y, _, w in PINS] + [(x, y, 19, 'cup hole') for x, y in CUP_HOLES] + [(x, y, 3.2, 'leg bolt') for x, y in LEGS] \
      + [(x, y, 3.2, 'tie bolt') for x, y in TIE_BOLTS]
    for i, a in enumerate(H):
        for b in H[i+1:]:
            g = np.hypot(a[0]-b[0], a[1]-b[1])-a[2]-b[2]
            if g < 3: bad.append(f'{a[3]} ({a[0]:.0f},{a[1]:.0f}) only {g:.1f} mm from {b[3]} ({b[0]:.0f},{b[1]:.0f})')
        for (y0, y1) in (P['boardA'], P['boardB']):
            if y0 < a[1] < y1 and min(a[1]-y0, y1-a[1], a[0]-P['rack_x0'], P['rack_x1']-a[0])-a[2] < 4: bad.append(f'{a[3]} {a[:2]} close to edge')
    # leg caps (28 mm) against ties
    for lx, ly in LEGS:
        for x, _, _ in TIES[1:]:
            if abs(lx-x) < 14+TIE_W/2: bad.append(f'leg {lx} hits tie {x}')
    # bolt heads / dishes above the board: anything lower than 8 mm over a bolt?
    for x, y, r, w in H:
        if 'bolt' in w:
            m = (np.hypot(allp[:, 0]-x, allp[:, 1]-y) < 9) & (allp[:, 2] > ZT-1) & (allp[:, 2] < ZT+8)
            if m.any(): bad.append(f'{w} head at {x},{y} touches a dish')
    # jets against pins, up to where each jet lands
    import jets as J; S = J.Scene(); near = 0
    for pipe, x, a, d, w in all_holes():
        o, dv = S.nozzle(pipe, x, a); h = S.cast(o, dv, 4.2 if pipe[0] == 'B' else 3.7)
        if h is None: bad.append(f'jet {pipe} {x} misses'); continue
        for q in PINS:
            g = seg_gap(o, dv, q, ZT, ZT+q[2], h[3])
            if g < 1.6+d/2+.7: near += 1; print(f'  jet {pipe} x={x:.0f} angle {a} for {w} clips pin "{q[3]}" at ({q[0]:.0f},{q[1]:.0f}), gap {g:.1f}')
    print(f'  {near} jets clip a pin'); return bad

if __name__ == '__main__':
    b = checks(); print('PROBLEMS:' if b else 'no collisions', *b, sep='\n  ')
    print(len(PINS), 'pins,', round(sum(p[2]+T for p in PINS)/1000, 2), 'm of rod per rack')
