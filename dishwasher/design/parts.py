"""parts.py - every hole in every part you drill, worked out from geometry.py.
   python3 design/parts.py    prints the tables and checks that nothing collides"""
import numpy as np, geometry as G
from geometry import P
from run import all_holes

ZT, T = P['board_top'], P['board_t']
XS = lambda k: [P[f'{k}_x0'] + i*P[f'{k}_pitch'] for i in range(6)]
# Pins: (x, y, length above the board, what for). Offsets come from where a vertical pin first touches the dish.
PINS = [(x-11, s*92, 87, 'plate front') for x in XS('plate') for s in (-1, 1)] \
     + [(x+5.5, s*66, 27, 'plate back') for x in XS('plate') for s in (-1, 1)] \
     + [(x-2, s*66, 87, 'bowl front') for x in XS('bowl') for s in (-1, 1)] \
     + [(x+32.5, s*66, 27, 'bowl back') for x in XS('bowl') for s in (-1, 1)] \
     + [(x+24*np.cos(a), P['cup_y']+24*np.sin(a), P['cup_lift']+P['cup_h']-1, 'cup') for x in XS('cup') for a in np.radians((90, 210, 330))]
CUP_HOLES = [(x, P['cup_y']) for x in XS('cup')]                       # 1-1/2 in hole saw
LEGS = [(-180, -100), (180, -100), (-180, 80), (180, 80)]
TIE_W = 20
TIES = [(-251, -165, 90), (-34, -182, 158), (261, -182, 158)]         # cross ties under the boards: centre x, from y, to y
TIE_BOLT_Y = (-120, -75, 80)                                           # through board A, A, B
CUT_BOLTS = [(TIES[k][0], y) for k in (1, 2) for y in (115, 151)]       # bar + tie + foot board, 5 in bolts
CUT_X = [P['cut_x0'] + k*P['cut_pitch'] for k in range(18)]
CUT_ORDER = ['spoon', 'knife', 'fork']
BAR_X = (-80, 270)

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
    # ties against dish bottoms and jets
    for x, _, _ in TIES:
        m = (abs(allp[:, 0]-x) < TIE_W/2+3) & (allp[:, 2] > ZT-2*T-3) & (allp[:, 2] < ZT-T+3) & (allp[:, 1] < 123)
        if m.any(): bad.append(f'tie {x} touches a dish: x {allp[m][:,0].min():.0f}..{allp[m][:,0].max():.0f} y {allp[m][:,1].min():.0f}..{allp[m][:,1].max():.0f}')
        n = [h for h in all_holes() if h[0][0] == 'B' and abs(h[1]-x) < TIE_W/2+4]
        if n: bad.append(f'tie {x} blocks jets {n}')
        n = [k+1 for k, cx in enumerate(CUT_X) if abs(cx-x) < TIE_W/2+8]
        if n: print('  note: tie', x, 'sits in line with cutlery slots', n)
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
      + [(x, y, 3.2, 'tie bolt') for x, _, _ in TIES for y in TIE_BOLT_Y]
    for i, a in enumerate(H):
        for b in H[i+1:]:
            g = np.hypot(a[0]-b[0], a[1]-b[1])-a[2]-b[2]
            if g < 3: bad.append(f'{a[3]} ({a[0]:.0f},{a[1]:.0f}) only {g:.1f} mm from {b[3]} ({b[0]:.0f},{b[1]:.0f})')
        for (y0, y1) in (P['boardA'], P['boardB']):
            if y0 < a[1] < y1 and min(a[1]-y0, y1-a[1], a[0]-P['rack_x0'], P['rack_x1']-a[0])-a[2] < 4: bad.append(f'{a[3]} {a[:2]} close to edge')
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
    import jets as J; S = J.Scene(); near = 0
    for pipe, x, a, d, w in all_holes():
        o, dv = S.nozzle(pipe, x, a); h = S.cast(o, dv)
        if h is None: bad.append(f'jet {pipe} {x} misses'); continue
        for q in PINS:
            g = seg_gap(o, dv, q, ZT, ZT+q[2], h[3])
            if g < 1.6+d/2+.7: near += 1; print(f'  jet {pipe} x={x:.0f} angle {a} for {w} clips pin "{q[3]}" at ({q[0]:.0f},{q[1]:.0f}), gap {g:.1f}')
    print(f'  {near} jets clip a pin'); return bad

if __name__ == '__main__':
    b = checks(); print('PROBLEMS:' if b else 'no collisions', *b, sep='\n  ')
    print(len(PINS), 'pins,', round(sum(p[2]+T for p in PINS)/1000, 2), 'm of rod per rack')
