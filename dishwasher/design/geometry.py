"""geometry.py - every dimension of the machine, and the shapes built from them.

Units: mm and degrees. Origin: tub floor, middle of the rack (the tub's own middle is at y = tub_y0).
  X = along the long side (plates end is -X), Y = front(-) to back(+), Z = up.
Change a number in P, run `python3 design/run.py`, and the drawings, drill
templates and coverage report all follow.
"""
import numpy as np

P = dict(
    # bought parts (measure yours, then correct these)
    tub_L=556, tub_W=410, tub_H=308, tub_y0=-16, tilt=5.1, tilt_y=2.6, fill_L=5.0,           # Sterilite 80 qt gasket box 3938, inside at the bottom
    plate_d=216, plate_h=19, glass_t=2.5,       # Corelle 8.5 in
    bowl_d=159, bowl_h=51,                      # Corelle 18 oz
    cup_open=76, cup_max=84, cup_h=96, cup_base=58,   # 10 oz steel cup (base is my guess)
    pipe_od=15.9, pipe_id=12.4,                 # 1/2 in CTS CPVC spray pipes
    board_t=12.7, pin_d=3.2,
    # rack
    rack_x0=-265, rack_x1=270, board_top=90,                   # height of the board's top face above the tub floor
    gapA=-55, gapB=55,                          # plates and bowls straddle this gap between the boards
    boardA=(-182, -55), boardB=(55, 105), cutlery_bar=(108, 158),
    plate_x0=-212, plate_pitch=31, plate_lean=10.5, plate_rim=(-18.5, 178.2),      # where the rim's centre rests: x from the slot, height
    bowl_x0=-24, bowl_pitch=46, bowl_lean=16, bowl_rim=(0, 140.7),
    notch_d=10.3, plate_notch=-2, bowl_notch=18,        # 13/32 in half holes in the inner edges of boards A and B; every rim drops into a pair
    cup_x0=-224, cup_pitch=88, cup_y=-147, cup_lift=13,
    cut_x0=-68.4, cut_pitch=17.4, cut_y=133, cut_yaw=30, cut_foot=39, cut_bar_top=140,
    pin_L=121,                                  # every pin is this long and shows 108 mm above the board
    # pipes (axis positions)
    F_y=-208, R_y=176, FR_z=280, B_z=49, B_ys=(-147, -32, 32),
)

def cut_xs(p=None):
    """Centre x of the 18 cutlery slots. Two sit left of the middle rack tie and sixteen right of it."""
    p = p or P
    return [p['cut_x0'] + (k*p['cut_pitch'] if k < 2 else 51.4 + (k-2)*p['cut_pitch']) for k in range(18)]

def rot(axis, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return {'x': np.array([[1,0,0],[0,c,-s],[0,s,c]]),
            'y': np.array([[c,0,s],[0,1,0],[-s,0,c]]),
            'z': np.array([[c,-s,0],[s,c,0],[0,0,1]])}[axis]

class Piece:
    """A dish as two surfaces ('in' and 'out'), each a grid of points with normals."""
    def __init__(self, kind, i, sides):
        self.kind, self.i, self.sides = kind, i, sides   # {name: (pts[n,3], normals[n,3], tris[m,3,3])}
    @property
    def name(self): return f'{self.kind}{self.i+1}'
    def points(self): return np.vstack([s[0] for s in self.sides.values()])

def revolve(profile, sign, R, origin, nphi=48):
    """profile: list of (axial, radius). Local axis = +z, turned by R and moved to origin."""
    prof = np.array(profile, float)
    # resample by arc length, about 7 mm steps
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]
    n = max(4, int(seg[-1] / 7) + 1); t = np.linspace(0, seg[-1], n)
    a, r = np.interp(t, seg, prof[:, 0]), np.interp(t, seg, prof[:, 1])
    ph = np.linspace(0, 2*np.pi, nphi, endpoint=False)
    A, PH = np.meshgrid(a, ph, indexing='ij'); Rr = np.repeat(r[:, None], nphi, 1)
    pts = np.stack([Rr*np.cos(PH), Rr*np.sin(PH), A], -1)
    da, dr = np.gradient(a), np.gradient(r)
    nr, na = -da, dr                                    # normal of the meridian curve, pointing to the axis/open side
    L = np.hypot(nr, na); nr, na = nr/L, na/L
    nrm = np.stack([nr[:, None]*np.cos(PH), nr[:, None]*np.sin(PH), np.repeat(na[:, None], nphi, 1)], -1) * sign
    ii, jj = np.meshgrid(np.arange(n-1), np.arange(nphi), indexing='ij')
    j2 = (jj+1) % nphi
    t1 = np.stack([pts[ii, jj], pts[ii+1, jj], pts[ii+1, j2]], -2).reshape(-1, 3, 3)
    t2 = np.stack([pts[ii, jj], pts[ii+1, j2], pts[ii, j2]], -2).reshape(-1, 3, 3)
    T = np.concatenate([t1, t2])
    f = lambda v: v @ R.T
    return f(pts.reshape(-1, 3)) + origin, f(nrm.reshape(-1, 3)), f(T) + origin

def plate_profile(p):   # flat base, rising rim. axial 0 = inside of base
    r, h = p['plate_d']/2, p['plate_h'] - p['glass_t']
    return [(0, 1), (0, 62), (2, 74), (6.5, 88), (h, r)]
def bowl_profile(p):
    r, h = p['bowl_d']/2, p['bowl_h'] - p['glass_t']
    return [(0, 1), (0, 32), (3, 42), (12, 58), (25, 69), (h, r)]
def cup_profile(p):
    return [(0, 1), (0, p['cup_base']/2-2), (3, p['cup_base']/2), (p['cup_h'], p['cup_open']/2)]

def shell(kind, i, prof, t, R, origin):
    pin = revolve(prof, +1, R, origin)
    out = [(a - (t if r < prof[-1][1]*0.8 else t*0.6), r + (0 if r < prof[-1][1]*0.5 else t*0.8)) for a, r in prof]
    pout = revolve(out, -1, R, origin)
    return Piece(kind, i, {'in': pin, 'out': pout})

def leaning(p, kind, prof, t):
    """Six plates or bowls, rims in their notches, eating side facing -X (the pump end) and down."""
    dx, z = p[kind+'_rim']; R = rot('z', 180) @ rot('y', 90 + p[kind+'_lean']); h = np.array([0, 0, prof[-1][0]])
    return [shell(kind, i, prof, t, R, np.array([p[kind+'_x0'] + i*p[kind+'_pitch'] + dx, (p['gapA']+p['gapB'])/2, z]) - R @ h) for i in range(6)]
def plates(p): return leaning(p, 'plate', plate_profile(p), p['glass_t'])
def bowls(p): return leaning(p, 'bowl', bowl_profile(p), p['glass_t'])

def cups(p):
    out = []
    for i in range(6):
        R = rot('x', 180)              # upside down
        rimc = np.array([p['cup_x0'] + i*p['cup_pitch'], p['cup_y'], p['board_top'] + p['cup_lift']])
        org = rimc - R @ np.array([0, 0, p['cup_h']])
        out.append(shell('cup', i, cup_profile(p), 0.8, R, org))
    return out

CUT = {  # half-width outline: (height from the bottom end, half width)
    'fork':  [(0, 9), (5, 10.3), (60, 8), (118, 4), (132, 12), (150, 15.9), (170, 14), (190, 11)],
    'spoon': [(0, 8), (5, 9.5), (60, 7), (117, 4), (130, 12), (155, 19), (175, 14), (184, 5)],
    'knife': [(0, 4), (8, 8), (60, 9.5), (117, 9), (122, 8), (150, 11.1), (200, 11), (219, 7)],  # blade DOWN
}
def cutlery(p):
    out, order = [], ['spoon', 'knife', 'fork']
    count = dict.fromkeys(order, 0)
    a = np.radians(p['cut_yaw'])
    for k in range(18):
        kind = order[k % 3]; prof = np.array(CUT[kind], float)
        zs = np.arange(3, prof[-1, 0], 6.0)
        hw = np.interp(zs, prof[:, 0], prof[:, 1])
        us = np.linspace(-1, 1, 5)
        base = np.array([cut_xs(p)[k], p['cut_y'], p['cut_foot']])
        across = np.array([np.sin(a), np.cos(a), 0]); n = np.array([np.cos(a), -np.sin(a), 0])
        pts = (base + zs[:, None, None]*np.array([0, 0, 1.]) + (hw[:, None]*us)[:, :, None]*across)
        sides = {}
        for nm, sg in (('A', 1), ('B', -1)):
            q = pts + n*sg*1.2
            t = []
            for r in range(len(zs)-1):
                for c in range(4):
                    t += [[q[r, c], q[r+1, c], q[r+1, c+1]], [q[r, c], q[r+1, c+1], q[r, c+1]]]
            sides[nm] = (q.reshape(-1, 3), np.tile(n*sg, (q.shape[0]*5, 1)), np.array(t))
        out.append(Piece(kind, count[kind], sides)); count[kind] += 1
    return out

def all_pieces(p=P): return plates(p) + bowls(p) + cups(p) + cutlery(p)

def boxes(p):
    """Rack boards as axis-aligned boxes (they can block jets). Holes are handled in jets.py."""
    x0, x1, zt = p['rack_x0'], p['rack_x1'], p['board_top']
    return {'A': (x0, x1, *p['boardA'], zt-p['board_t'], zt), 'B': (x0, x1, *p['boardB'], zt-p['board_t'], zt)}
