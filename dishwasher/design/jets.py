"""jets.py - aims every jet, then checks which part of every dish gets wet.

Every hole is drilled straight through one wall of a pipe that runs along X, so a
jet is fully described by (pipe, x, angle round the pipe). Nothing is drilled at a slant.

Coverage model (deliberately simple and on the low side):
  1. Follow the jet as it leaves the hole and sags under gravity. The first dish it meets is the one it washes.
  2. At the impact point it wets a patch of half-width W = 4/3 R, stretched 2x
     forwards when it lands at a shallow angle. R is the measured film-jump radius
     formula from Wilson / Aouad et al. (arXiv 2407.14555) for the worst contact angle.
  3. From that patch, water runs downhill along the surface in a strip of the same
     width until it reaches an edge. Splash, drips and rebounds count as nothing.
"""
import numpy as np
from scipy.spatial import cKDTree
from geometry import P, all_pieces

RHO, MU, GAMMA, G = 988., 5.57e-4, 0.068, 9.81
def jet_flow(d_mm, bar, cd=0.62):                       # litres per minute
    return cd*np.pi/4*(d_mm/1000)**2*np.sqrt(2*bar*1e5/RHO)*60000
def jump_radius(q_lpm, beta=90.):                       # mm
    q = q_lpm/60000
    return 276*(RHO**2*q**3/(MU*GAMMA*(1-np.cos(np.radians(beta)))))**0.25

# Rule 27DA pump at 12.0 V, read off the maker's graph: head (m) against flow (L/min)
PUMP_H = np.array([0, .61, .91, 1.22, 1.52, 1.83, 2.13, 2.44, 2.74, 3.05])
PUMP_Q = np.array([72.5, 59.6, 52.7, 45.1, 38.8, 32.2, 24.9, 17.7, 9.8, 0])
LOSS_M, LOSS_AT = 0.65, 39.                             # my estimate: metres lost in hose, tees and header at 39 L/min
def speed(bar): return float(np.sqrt(2*bar*1e5/RHO))      # m/s
def operating_point(low, top, lift_m=.03, higher_m=.231):
    """Where the pump curve meets the holes. low/top: hole sizes (mm) in the floor pipes and in the top pipes, which sit higher.
    Returns (flow L/min, (bar at the floor pipes, bar at the top pipes), pipe loss m)."""
    for q in np.arange(5, 70, .05):
        loss = LOSS_M*(q/LOSS_AT)**2
        jet = np.interp(q, PUMP_Q[::-1], PUMP_H[::-1]) - lift_m - loss
        if jet <= 0: return None
        b = tuple(max(0, h)*RHO*G/1e5 for h in (jet, jet-higher_m))
        if sum(jet_flow(d, b[0]) for d in low) + sum(jet_flow(d, b[1]) for d in top) <= q: return q, b, loss

class Scene:
    def __init__(self, p=P):
        self.p, self.pcs = p, all_pieces(p)
        t = np.radians(p['tilt']); ty = np.radians(p['tilt_y'])
        d = np.array([-np.tan(t), np.tan(ty), -1.]); self.down = d/np.linalg.norm(d)      # the rear pump corner (-X, +Y) sits lowest
        self.surf = [(q, s) for q in self.pcs for s in q.sides]           # surface id -> (piece, side)
        self.T = np.concatenate([q.sides[s][2] for q, s in self.surf])
        self.tid = np.concatenate([np.full(len(q.sides[s][2]), k) for k, (q, s) in enumerate(self.surf)])
        self.pt = [q.sides[s][0] for q, s in self.surf]
        self.nm = [q.sides[s][1] for q, s in self.surf]
        self.tree = [cKDTree(a) for a in self.pt]
        self.area = [self._weights(k) for k in range(len(self.surf))]
        self.v0, self.e1, self.e2 = self.T[:, 0], self.T[:, 1]-self.T[:, 0], self.T[:, 2]-self.T[:, 0]
        self.lo, self.hi = self.T.min(1), self.T.max(1)

    def _weights(self, k):
        q, s = self.surf[k]; pts, _, tri = q.sides[s]
        ar = np.linalg.norm(np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]), axis=1)/2
        w = np.zeros(len(pts)); idx = self.tree[k].query(tri.reshape(-1, 3))[1].reshape(-1, 3)
        for c in range(3): np.add.at(w, idx[:, c], ar/3)
        return w

    def nozzle(self, pipe, x, ang):
        """ang: degrees up from horizontal, 0 = towards +Y, 90 = straight up, 180 = towards -Y."""
        p = self.p; a = np.radians(ang); d = np.array([0, np.cos(a), np.sin(a)])
        y, z = {'F': (p['F_y'], p['FR_z']), 'R': (p['R_y'], p['FR_z'])}.get(pipe) or (p['B_ys'][int(pipe[1])-1], p['B_z'])
        return np.array([x, y, z]) + d*p['pipe_od']/2, d

    def blocked_by_board(self, o, d):
        """Rack boards are solid except the 38 mm holes under the cups."""
        if d[2] <= 0.05: return False
        p = self.p; h = o + d*((p['board_top']-p['board_t']-o[2])/d[2])
        if o[2] > p['board_top']: return False
        for y0, y1 in (p['boardA'], p['boardB']):
            if y0-2 < h[1] < y1+2:
                cx = p['cup_x0'] + p['cup_pitch']*np.round((h[0]-p['cup_x0'])/p['cup_pitch'])
                if not (np.hypot(h[0]-cx, h[1]-p['cup_y']) < 17): return True
        return False

    def cast(self, o, d, v):
        """Follow a jet leaving o along d at v m/s, sagging under gravity, in short straight steps.
        First hit: (surface id, point, sine of the impact angle, path length mm, direction at impact) or None."""
        if self.blocked_by_board(o, d): return None
        far = 0.; g = np.array([0, 0, -9810.]); vel = d*v*1000; dt = .03/v              # 30 mm steps
        for _ in range(16):
            new = vel + g*dt; step = (vel+new)/2*dt; L = float(np.linalg.norm(step)); h = self._ray(o, step/L, L, far == 0)
            if h: return h[0], h[1], h[2], far+h[3], step/L
            o, vel, far = o+step, new, far+L
        return None

    def _ray(self, o, d, L, first):
        m = np.where((self.lo[:, 0] <= max(o[0], o[0]+L*d[0])) & (self.hi[:, 0] >= min(o[0], o[0]+L*d[0])))[0]
        v0, e1, e2 = self.v0[m], self.e1[m], self.e2[m]
        h = np.cross(d, e2); a = (e1*h).sum(1); ok = np.abs(a) > 1e-9
        f = np.where(ok, 1/np.where(ok, a, 1), 0); s = o - v0
        u = f*(s*h).sum(1); q = np.cross(s, e1); v = f*(d*q).sum(1); t = f*(e2*q).sum(1)
        hit = ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > (1 if first else 0)) & (t <= L)
        if not hit.any(): return None
        i = np.where(hit)[0][np.argmin(t[hit])]
        k = self.tid[m[i]]; P0 = o + d*t[i]
        n = self.nm[k][self.tree[k].query(P0)[1]]
        return k, P0, -float(d @ n), float(t[i])

    def paint(self, k, P0, d, W):
        """Mask of the sample points on surface k wetted by a jet landing at P0."""
        pts, nm, tree = self.pt[k], self.nm[k], self.tree[k]
        n = nm[tree.query(P0)[1]]
        sin = abs(d @ n)
        fwd = d - (d @ n)*n; L = np.linalg.norm(fwd)
        fwd = fwd/L if L > 1e-3 else np.cross(n, [1, 0, 0.1])
        side = np.cross(n, fwd); r = pts - P0
        a, b, c = r @ fwd, r @ side, r @ n
        reach = W*(1 + (1-sin))                                     # shallow jets run on further
        patch = (np.abs(c) < 12) & ((np.where(a > 0, a/reach, a/W)**2 + (b/W)**2) < 1) & (nm @ n > 0.5)
        wet = patch.copy()
        # run downhill from the middle and eight points round the edge of the patch
        for s0, s1 in ((0, 0), (.8, 0), (.6, .6), (.6, -.6), (0, .8), (0, -.8), (-.6, .6), (-.6, -.6), (-.8, 0)):
            q = P0 + fwd*s0*reach + side*s1*W
            for f in (1, .8, .6, .4, .2):                            # on a small target, start closer in
                j = tree.query(P0 + f*(q-P0))
                if j[0] < 5: break
            else: continue
            q = pts[j[1]].copy()
            for _ in range(120):
                m = nm[tree.query(q)[1]]
                g = self.down - (self.down @ m)*m
                gl = np.linalg.norm(g)
                if gl < 0.12 or m @ self.down > 0.9: break                   # flat, or facing down so far it drips
                q2 = q + g/gl*4
                dist, jj = tree.query(q2)
                if dist > 7: break                                   # ran off the edge
                q = q2 + ((pts[jj]-q2) @ nm[jj])*nm[jj]
                wet[tree.query_ball_point(q, W*0.6)] = True
        return wet
