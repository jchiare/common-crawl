"""run.py - prints the coverage and hydraulics report, writes results.json.
   python3 design/run.py          nominal build
   python3 design/run.py 24       plus 24 random sloppy builds (hole +-2 mm and +-5 deg, dishes +-2 mm)"""
import json, os, sys, collections, numpy as np
from multiprocessing import Pool
from geometry import P, cut_xs
import jets as J
HERE = os.path.dirname(os.path.abspath(__file__))
PAT = json.load(open(os.path.join(HERE, 'holes.json')))
SLOT = {'plate': ('plate_x0', 'plate_pitch', 6), 'bowl': ('bowl_x0', 'bowl_pitch', 6), 'cup': ('cup_x0', 'cup_pitch', 6)}

def all_holes(p=P):
    """[(pipe, x, angle, diameter, what it washes)]"""
    H = []
    for key, holes in PAT.items():
        if key == 'cutlery':
            for k in range(18):
                for j, pipe, dx, ang, d in holes:
                    if k == 0 and pipe == 'F': continue          # plate 6 hides this one; its hole would only waste water
                    if j == k % 3: H.append((pipe, cut_xs(p)[k]+dx, ang, d, f'cutlery {k+1}'))
        else:
            kind, side = key.split('_'); x0, dp, n = SLOT[kind]
            for i in range(n):
                H += [(pipe, p[x0]+i*p[dp]+dx, ang, d, f'{kind} {i+1} {side}') for pipe, dx, ang, d in holes]
    out = [h for h in H if not h[4].startswith('cutlery')]
    for pipe, x, ang, d, w in (h for h in H if h[4].startswith('cutlery')):      # nudge a cutlery hole that lands on another hole
        for dx in (0, 1, -1, 2, -2, 3, -3, 4, -4):
            if all(b[0] != pipe or np.hypot(x+dx-b[1], np.radians(ang-b[2])*p['pipe_od']/2) >= 4 for b in out): break
        out.append((pipe, x+dx, ang, d, w))
    return sorted(out)

def hydraulics(H):
    """One pump feeds the three floor pipes and the two top pipes."""
    low, top = [h[3] for h in H if h[0][0] == 'B'], [h[3] for h in H if h[0] in 'FR']
    return {'wash pump': (len(H), *J.operating_point(low, top))}

def coverage(H, bar, S=None, rng=None, beta=90.):
    S = S or J.Scene(); wet = [np.zeros(len(a), bool) for a in S.pt]; miss = 0
    for pipe, x, ang, d, _ in H:
        if rng is not None: x, ang = x + rng.uniform(-2, 2), ang + rng.uniform(-5, 5)
        b = bar[0] if pipe[0] == 'B' else bar[1]
        o, dv = S.nozzle(pipe, x, ang); h = S.cast(o, dv, J.speed(b))
        if h is None or h[2] < .05: miss += 1; continue
        wet[h[0]] |= S.paint(h[0], h[1], h[4], 4/3*J.jump_radius(J.jet_flow(d, b), beta))
    r = {}
    for k, (q, s) in enumerate(S.surf): r[q.name, s] = float((S.area[k]*wet[k]).sum()/S.area[k].sum())
    return r, miss, wet, S

def sloppy(seed, BETA=90.):
    rng = np.random.default_rng(seed); p = dict(P)
    for k in ('plate_x0', 'bowl_x0', 'cup_x0', 'cut_x0'): p[k] = P[k] + rng.uniform(-2, 2)
    p['plate_lean'] = P['plate_lean'] + rng.uniform(-2, 2); p['bowl_lean'] = P['bowl_lean'] + rng.uniform(-3, 3)
    H = all_holes(); hy = list(hydraulics(H).values())
    r, m, _, _ = coverage(H, hy[0][2], J.Scene(p), rng, BETA); return group(r)

def group(r):
    g = collections.defaultdict(list)
    for (n, s), v in r.items():
        kind = n.rstrip('0123456789')
        g[('cutlery' if kind in ('fork', 'knife', 'spoon') else kind) + {'in': ' dirty side', 'out': ' back', 'A': ' face A', 'B': ' face B'}[s]].append(v)
    return {k: (min(v), sum(v)/len(v)) for k, v in g.items()}

if __name__ == '__main__':
    H = all_holes(); hy = hydraulics(H)
    for n, (c, q, b, f) in hy.items(): print(f'{n}: {c} holes, {q:.1f} L/min, {b[0]*100:.1f} kPa at the floor pipes ({J.speed(b[0]):.1f} m/s), {b[1]*100:.1f} kPa at the top pipes ({J.speed(b[1]):.1f} m/s), pipe loss {f:.2f} m')
    near = [(a, b) for i, a in enumerate(H) for b in H[i+1:] if a[0] == b[0] and np.hypot(a[1]-b[1], np.radians(a[2]-b[2])*P['pipe_od']/2) < 3.9]
    print(f'{len(near)} pairs of holes closer than 4 mm', *[f'\n   {a} / {b}' for a, b in near[:12]])
    v = list(hy.values()); r, miss, _, S = coverage(H, v[0][2])
    print(f'{len(H)} holes, {miss} miss everything'); g = group(r)
    easy = group(coverage(H, v[0][2], S, None, 45.)[0])
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    with Pool(4) as pool: mc = pool.map(sloppy, range(n)) if n else []
    print(f"{'surface':22}worst  mean  mean if water wets well" + ('   sloppy-build mean (range)' if n else ''))
    rep = {}
    for k, (lo, me) in g.items():
        t = [m[k][1] for m in mc]; rep[k] = dict(worst=round(lo, 3), mean=round(me, 3), mean_easy=round(easy[k][1], 3))
        if n: rep[k].update(sloppy_mean=round(float(np.mean(t)), 3), sloppy_min=round(min(t), 3))
        print(f'{k:22}{lo:.2f}   {me:.2f}  {easy[k][1]:.2f}                  ' + (f'   {np.mean(t):.2f} ({min(t):.2f}-{max(t):.2f})' if n else ''))
    area = {}
    for k, (q, s) in enumerate(S.surf): area[q.kind] = area.get(q.kind, 0) + float(S.area[k].sum())/1e6
    print('wet area m2:', {k: round(a, 3) for k, a in area.items()}, 'total', round(sum(area.values()), 2))
    json.dump(dict(hydraulics={k: [v[0], float(v[1]), [float(x) for x in v[2]], float(v[3])] for k, v in hy.items()}, coverage=rep, area_m2=area, holes=len(H)), open(os.path.join(HERE, 'results.json'), 'w'), indent=1)
