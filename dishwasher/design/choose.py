"""choose.py - picks the hole pattern for one slot of each kind, then repeats it.

For every surface it tries every hole position on a 2 mm x 5 degree grid, blurs each
result over 12 random drilling errors (+-2 mm, +-5 degrees), and greedily keeps the hole
that adds the most area to the average build. Output: holes.json (pattern per slot, relative to the slot)."""
import json, os, sys, numpy as np
from multiprocessing import Pool
from geometry import P
if __name__ == '__mp_main__' or __name__ == '__main__':
    for a in sys.argv[1:]: P[a.split('=')[0]] = float(a.split('=')[1])      # e.g. plate_lean=5 to try a variant
from jets import Scene, jump_radius, jet_flow

BAR = 0.085                                   # expected jet pressure, checked in run.py
TRIES = 12
D_STD, D_CUP, D_CUT = 1.59, 3.18, 1.19        # 1/16, 1/8 and 3/64 inch drill bits, in mm
B, T = ('B2', 'B3'), ('F', 'R')
ANG = {'F': range(-70, 16, 5), 'R': range(165, 251, 5), 'B1': [90], 'B2': range(50, 131, 5), 'B3': range(50, 131, 5)}
#        kind    side  pipes   hole   how many
JOBS = [('plate', 'in', B, D_STD, 5), ('plate', 'out', T, D_STD, 2),
        ('bowl', 'in', B, D_STD, 4), ('bowl', 'out', T, D_STD, 2),
        ('cup', 'in', ('B1',), D_CUP, 1), ('cup', 'out', ('F',), D_STD, 1)]
PITCH = {'plate': ('plate_x0', 'plate_pitch'), 'bowl': ('bowl_x0', 'bowl_pitch'), 'cup': ('cup_x0', 'cup_pitch')}

def apart(a, b, pitch):
    """Distance between two holes on the pipe wall, also counting the copies in the next slots."""
    if a[0] != b[0]: return 99.
    dx = (a[1]-b[1]+pitch/2) % pitch - pitch/2
    return float(np.hypot(dx, np.radians(a[2]-b[2])*P['pipe_od']/2))

def work(job):
    kind, side, pipes, dia, n = job
    S = Scene(); W = 4/3*jump_radius(jet_flow(dia, BAR)); i = 2
    k = next(j for j, (q, s) in enumerate(S.surf) if q.kind == kind and q.i == i and s == side)
    x0 = P[PITCH[kind][0]] + i*P[PITCH[kind][1]]; w = S.area[k]/S.area[k].sum()
    xs = np.arange(-60, 70, 2.); xs = xs[xs > -20] if kind == 'plate' else xs           # keep clear of the header fittings
    cands, masks = [], []; rng = np.random.default_rng(1)
    for pipe in pipes:
        an = list(ANG[pipe]); M = np.zeros((len(xs), len(an), len(w)), bool)
        for a, x in enumerate(xs):
            for b, g in enumerate(an):
                o, d = S.nozzle(pipe, x0+x, g); h = S.cast(o, d)
                if h and h[0] == k and h[2] > 0.1: M[a, b] = S.paint(k, h[1], d, W)
        for a in range(1, len(xs)-1):
            for b in range(len(an)):
                if not M[a, b].any(): continue
                da, db = rng.integers(-1, 2, TRIES), rng.integers(-1, 2, TRIES)
                cands.append((pipe, xs[a], an[b])); masks.append(M[a+da, np.clip(b+db, 0, len(an)-1)])
    masks = np.array(masks); got = np.zeros((TRIES, len(w)), bool); pick = []; prog = []
    pitch = P[PITCH[kind][1]]; free = lambda c, others: all(apart(c, o, pitch) >= 5 for o in others)
    for _ in range(n):                                   # add the hole that helps the average sloppy build most
        g = ((masks & ~got) @ w).mean(1) * [free(c, pick) for c in cands]; c = int(np.argmax(g))
        got |= masks[c]; pick.append([cands[c][0], float(cands[c][1]), int(cands[c][2]), dia]); prog.append(round(float((got @ w).mean()), 2))
    for r in range(n):                                   # then re-pick each hole once with the others in place
        idx = [next(j for j, q in enumerate(cands) if [q[0], q[1], q[2]] == p[:3]) for p in pick]
        rest = np.any(masks[[j for m, j in enumerate(idx) if m != r]], 0) if n > 1 else np.zeros_like(got)
        g = ((masks & ~rest) @ w).mean(1) * [free(c, pick[:r]+pick[r+1:]) for c in cands]; c = int(np.argmax(g)); pick[r] = [cands[c][0], float(cands[c][1]), int(cands[c][2]), dia]
        got = rest | masks[c]
    return kind, side, pick, float((got @ w).mean()), prog

def cutlery_job(job):
    """One small hole per face: try aims, keep the one that does best on average over all six and over small errors."""
    j, pipe = job; S = Scene(); W = 4/3*jump_radius(jet_flow(D_CUT, BAR)); best = (-1,)
    ks = [k for k in range(18) if k % 3 == j and not (k == 0 and pipe == 'F')]
    ref = {(q.kind, q.i, s): n for n, (q, s) in enumerate(S.surf)}; side = 'A' if pipe == 'F' else 'B'
    score = {}
    for dx in range(-14, 15, 2):
        for g in (range(-30, 6, 3) if pipe == 'F' else range(177, 256, 3)):
            t = 0
            for k in ks:
                n = ref[('spoon', 'knife', 'fork')[j], k//3, side]
                o, d = S.nozzle(pipe, P['cut_x0'] + k*P['cut_pitch'] + dx, g); h = S.cast(o, d)
                if h and h[0] == n and h[2] > .1: t += (S.area[n]*S.paint(n, h[1], d, W)).sum()/S.area[n].sum()
            score[dx, g] = t/len(ks)
    for (dx, g), v in score.items():
        near = [score.get((dx+a, g+b), 0) for a in (-2, 0, 2) for b in (-3, 0, 3)]
        if np.mean(near) > best[0]: best = (np.mean(near), v, dx, g)
    return [j, pipe, float(best[2]), best[3], D_CUT], round(float(best[0]), 2), round(float(best[1]), 2)

if __name__ == '__mp_main__' or __name__ == '__main__':
    for a in sys.argv[1:]: P[a.split('=')[0]] = float(a.split('=')[1])      # e.g. plate_lean=5 to try a variant
from jets import Scene, jump_radius, jet_flow

BAR = 0.085                                   # expected jet pressure, checked in run.py
TRIES = 12
D_STD, D_CUP, D_CUT = 1.59, 3.18, 1.19        # 1/16, 1/8 and 3/64 inch drill bits, in mm
B, T = ('B2', 'B3'), ('F', 'R')
ANG = {'F': range(-70, 16, 5), 'R': range(165, 251, 5), 'B1': [90], 'B2': range(50, 131, 5), 'B3': range(50, 131, 5)}
#        kind    side  pipes   hole   how many
JOBS = [('plate', 'in', B, D_STD, 5), ('plate', 'out', T, D_STD, 2),
        ('bowl', 'in', B, D_STD, 4), ('bowl', 'out', T, D_STD, 2),
        ('cup', 'in', ('B1',), D_CUP, 1), ('cup', 'out', ('F',), D_STD, 1)]
PITCH = {'plate': ('plate_x0', 'plate_pitch'), 'bowl': ('bowl_x0', 'bowl_pitch'), 'cup': ('cup_x0', 'cup_pitch')}

def apart(a, b, pitch):
    """Distance between two holes on the pipe wall, also counting the copies in the next slots."""
    if a[0] != b[0]: return 99.
    dx = (a[1]-b[1]+pitch/2) % pitch - pitch/2
    return float(np.hypot(dx, np.radians(a[2]-b[2])*P['pipe_od']/2))

def work(job):
    kind, side, pipes, dia, n = job
    S = Scene(); W = 4/3*jump_radius(jet_flow(dia, BAR)); i = 2
    k = next(j for j, (q, s) in enumerate(S.surf) if q.kind == kind and q.i == i and s == side)
    x0 = P[PITCH[kind][0]] + i*P[PITCH[kind][1]]; w = S.area[k]/S.area[k].sum()
    xs = np.arange(-60, 70, 2.); xs = xs[xs > -20] if kind == 'plate' else xs           # keep clear of the header fittings
    cands, masks = [], []; rng = np.random.default_rng(1)
    for pipe in pipes:
        an = list(ANG[pipe]); M = np.zeros((len(xs), len(an), len(w)), bool)
        for a, x in enumerate(xs):
            for b, g in enumerate(an):
                o, d = S.nozzle(pipe, x0+x, g); h = S.cast(o, d)
                if h and h[0] == k and h[2] > 0.1: M[a, b] = S.paint(k, h[1], d, W)
        for a in range(1, len(xs)-1):
            for b in range(len(an)):
                if not M[a, b].any(): continue
                da, db = rng.integers(-1, 2, TRIES), rng.integers(-1, 2, TRIES)
                cands.append((pipe, xs[a], an[b])); masks.append(M[a+da, np.clip(b+db, 0, len(an)-1)])
    masks = np.array(masks); got = np.zeros((TRIES, len(w)), bool); pick = []; prog = []
    pitch = P[PITCH[kind][1]]; free = lambda c, others: all(apart(c, o, pitch) >= 5 for o in others)
    for _ in range(n):                                   # add the hole that helps the average sloppy build most
        g = ((masks & ~got) @ w).mean(1) * [free(c, pick) for c in cands]; c = int(np.argmax(g))
        got |= masks[c]; pick.append([cands[c][0], float(cands[c][1]), int(cands[c][2]), dia]); prog.append(round(float((got @ w).mean()), 2))
    for r in range(n):                                   # then re-pick each hole once with the others in place
        idx = [next(j for j, q in enumerate(cands) if [q[0], q[1], q[2]] == p[:3]) for p in pick]
        rest = np.any(masks[[j for m, j in enumerate(idx) if m != r]], 0) if n > 1 else np.zeros_like(got)
        g = ((masks & ~rest) @ w).mean(1) * [free(c, pick[:r]+pick[r+1:]) for c in cands]; c = int(np.argmax(g)); pick[r] = [cands[c][0], float(cands[c][1]), int(cands[c][2]), dia]
        got = rest | masks[c]
    return kind, side, pick, float((got @ w).mean()), prog

def cutlery():
    """One 1.2 mm hole per face, aimed at the head of each fork/spoon and the upper half of each knife."""
    out = []
    for j, kind in enumerate(('spoon', 'knife', 'fork')):
        z = P['cut_foot'] + {'spoon': 172, 'knife': 185, 'fork': 172}[kind]
        for pipe, y in (('F', P['F_y']), ('R', P['R_y'])):
            a = np.degrees(np.arctan2(z-P['FR_z'], P['cut_y']-y))
            out.append([j, pipe, 0.0, int(round(a % 360 if a < -90 else a)), D_CUT])
    return out

if __name__ == '__main__':
    pool = Pool(4); res = pool.map(work, JOBS); pat = {}
    for kind, side, pick, c, prog in res:
        pat[f'{kind}_{side}'] = pick; print(f'{kind:6}{side:4} average sloppy-build coverage {c:.2f} (hole by hole {prog})', pick)
    cut = pool.map(cutlery_job, [(j, p) for j in range(3) for p in 'FR'])
    pat['cutlery'] = [c[0] for c in cut]; print(*cut, sep='\n')
    json.dump(pat, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'holes.json'), 'w'), indent=1)
