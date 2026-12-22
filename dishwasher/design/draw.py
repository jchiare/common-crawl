"""draw.py - makes every drawing in drawings/ from geometry.py and parts.py.   python3 design/draw.py"""
import os, numpy as np, geometry as G, parts as Q
from geometry import P
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'drawings')
INK, DIM, FAINT = '#1c2733', '#b3401f', '#9aa7b3'
COL = dict(plate='#2f6fb3', bowl='#2c8f6b', cup='#8a5fb0', cutlery='#b07a1e', water='#3aa0d8', board='#e9e4d6', pipe='#d9c9a3')

class Svg:
    """Millimetre drawing. flip=True puts +y upwards."""
    def __init__(s, x0, y0, x1, y1, title, k=2.0):
        s.b = (x0, y0, x1, y1); s.k = k; s.e = []; s.title = title
    def X(s, x): return round((x-s.b[0])*s.k, 2)
    def Y(s, y): return round((s.b[3]-y)*s.k, 2)
    def add(s, t): s.e.append(t)
    def line(s, x0, y0, x1, y1, c=INK, w=1.5, dash=''): s.add(f'<line x1="{s.X(x0)}" y1="{s.Y(y0)}" x2="{s.X(x1)}" y2="{s.Y(y1)}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def rect(s, x0, y0, x1, y1, f='none', c=INK, w=1.5, dash='', r=0): s.add(f'<rect x="{s.X(min(x0,x1))}" y="{s.Y(max(y0,y1))}" width="{abs(x1-x0)*s.k:.2f}" height="{abs(y1-y0)*s.k:.2f}" rx="{r*s.k}" fill="{f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def circ(s, x, y, r, f='none', c=INK, w=1.5, dash=''): s.add(f'<circle cx="{s.X(x)}" cy="{s.Y(y)}" r="{r*s.k:.2f}" fill="{f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>')
    def poly(s, pts, f='none', c=INK, w=1.5, close=True, op=1): s.add(f'<{"polygon" if close else "polyline"} points="' + ' '.join(f'{s.X(x)},{s.Y(y)}' for x, y in pts) + f'" fill="{f}" stroke="{c}" stroke-width="{w}" fill-opacity="{op}" stroke-linejoin="round"/>')
    def text(s, x, y, t, size=13, c=INK, a='middle', rot=0, b=False):
        X, Y = s.X(x), s.Y(y); t = str(t).replace('&', '&amp;').replace('<', '&lt;')
        s.add(f'<text x="{X}" y="{Y}" font-size="{size}" fill="{c}" text-anchor="{a}"' + (f' transform="rotate({rot} {X} {Y})"' if rot else '') + (' font-weight="600"' if b else '') + f'>{t}</text>')
    def dimh(s, x0, x1, y, t=None, ext=None, off=2):
        for x in (x0, x1):
            if ext is not None: s.line(x, ext, x, y - 3*np.sign(ext-y), DIM, .7)
            s.line(x-2, y-2, x+2, y+2, DIM, 1.2)
        s.line(x0, y, x1, y, DIM, .9); s.text((x0+x1)/2, y+off, t or f'{abs(x1-x0):.0f}', 12.5, DIM)
    def dimv(s, y0, y1, x, t=None, ext=None, off=-2):
        for y in (y0, y1):
            if ext is not None: s.line(ext, y, x - 3*np.sign(ext-x), y, DIM, .7)
            s.line(x-2, y-2, x+2, y+2, DIM, 1.2)
        s.line(x, y0, x, y1, DIM, .9); s.text(x+off, (y0+y1)/2, t or f'{abs(y1-y0):.0f}', 12.5, DIM, rot=-90)
    def save(s, name):
        W, H = (s.b[2]-s.b[0])*s.k, (s.b[3]-s.b[1])*s.k
        open(os.path.join(OUT, name), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" font-family="Helvetica, Arial, sans-serif" role="img" aria-label="{s.title}"><title>{s.title}</title><rect width="100%" height="100%" fill="#fff"/>' + '\n'.join(s.e) + '</svg>')

def hull(pts):
    from scipy.spatial import ConvexHull
    return pts[ConvexHull(pts).vertices]
def section(q, ax):
    """Outline of a dish seen along an axis."""
    p = q.points(); return hull(p[:, ax])
KIND = lambda q: q.kind if q.kind in ('plate', 'bowl', 'cup') else 'cutlery'
PCS = G.all_pieces()
TX0, TX1, TY0, TY1 = -P['tub_L']/2, P['tub_L']/2, P['tub_y0']-P['tub_W']/2, P['tub_y0']+P['tub_W']/2
ZT, T = P['board_top'], P['board_t']; A, B = P['boardA'], P['boardB']; CB = P['cutlery_bar']

def end_view():
    s = Svg(-300, -75, 330, 385, 'End view: rack, dishes and jets', 2)
    s.poly([(TY0-14, P['tub_H']), (TY0, 0), (TY1, 0), (TY1+14, P['tub_H'])], '#f6fafc', INK, 2.5, False)
    s.poly([(TY0+.5, 0), (TY0-1.5, 44), (TY1+1.5, 44), (TY1-.5, 0)], '#cfe8f5', 'none', 0)
    s.line(TY0-30, P['tub_H']+4, TY1+30, P['tub_H']+4, INK, 4); s.text(-7, P['tub_H']+12, 'lid', 13)
    for q in PCS:
        if q.kind == 'plate' and q.i or q.kind == 'bowl' and q.i or q.kind == 'cup' and q.i: continue
        if KIND(q) == 'cutlery' and q.i: continue
        s.poly(section(q, [1, 2]), COL[KIND(q)], COL[KIND(q)], 1.2, op=.12)
    import jets as J; S = J.Scene(); done = set()
    for h in Q.all_holes():
        key = (h[4].rstrip('0123456789 ') if 'cutlery' in h[4] else h[4].split()[0]+h[4][-3:], h[0], h[2])
        if key in done: continue
        done.add(key); o, d = S.nozzle(h[0], h[1], h[2]); v = 4.2 if h[0][0] == 'B' else 3.7; c = S.cast(o, d, v)
        t = np.linspace(0, c[3]/v/1000, 9); s.poly([(o[1]+d[1]*v*1000*q, o[2]+d[2]*v*1000*q-4905*q*q) for q in t], 'none', COL['water'], 1.4, False)
    for y0, y1, z0, z1, n in ((*A, ZT-T, ZT, 'A'), (*B, ZT-T, ZT, 'B'), (*CB, P['cut_bar_top']-T, P['cut_bar_top'], 'C'), (*CB, P['cut_foot']+6-T, P['cut_foot']+6, 'D')):
        s.rect(y0, z0, y1, z1, COL['board']); s.text(y1-5, z0+3.5, n, 12, b=True)
    s.rect(-182, ZT-2*T, 158, ZT-T, COL['board'], INK, 1, '5 3'); s.rect(-102, ZT, 90, ZT+T, 'none', INK, .8, '3 3')
    for x, y, h, w in Q.PINS:
        s.line(y, ZT-T, y, ZT+h, '#555', 1.6)
    for x, y in Q.LEGS[::2]: s.rect(y-11, 0, y+11, ZT-T, 'none', FAINT, 1.2, '4 3')
    for n, y in zip(('B1', 'B2', 'B3'), P['B_ys']): s.circ(y, P['B_z'], 8, COL['pipe']); s.text(y, P['B_z']-17, n, 12.5, b=True)
    for n, y in (('F', P['F_y']), ('R', P['R_y'])): s.circ(y, P['FR_z'], 8, COL['pipe']); s.text(y+(14 if n == 'F' else -14), P['FR_z']+8, n, 12.5, b=True)
    s.dimh(P['F_y'], 0, 345, '208', P['FR_z']); s.dimh(0, P['R_y'], 345, str(P['R_y']), P['FR_z']); s.text(-7, 367, 'END VIEW, standing at the right-hand end and looking TOWARDS the pumps. One dish of each kind shown.', 13.5, b=True)
    s.dimv(0, P['FR_z'], 262, '280', P['R_y']+8); s.dimv(0, P['tub_H'], 288, '308 (tub inside)', TY1+14); s.dimv(0, ZT, 236, '90', B[1]); s.dimv(0, P['B_z'], -250, '49', P['B_ys'][0]-8); s.dimv(0, 44, -272, 'water ~45', TY0)
    s.dimh(-147, 0, -22, '147', 40); s.dimh(-32, 0, -38, '32', 40, -8); s.dimh(0, 32, -38, '32', 40, -8)
    s.dimh(TY0, TY1, -58, '410 at the tub floor', 0, -9); s.line(0, 330, 0, -30, FAINT, .8, '8 3 2 3'); s.text(3, 322, 'rack centre line, y = 0', 11, FAINT, 'start')
    s.text(205, -48, 'FRONT is left (cups). BACK is right (cutlery).', 12, a='middle'); s.save('1-end-view.svg')

def side_view():
    s = Svg(-420, -110, 420, 480, 'Front view: whole machine', 1.6)
    s.rect(-508, 0, 508, 0)
    e = s.e; s.e = []
    a = -P['tilt']
    s.poly([(TX0-16, P['tub_H']), (TX0, 0), (TX1, 0), (TX1+16, P['tub_H'])], '#f6fafc', INK, 2.5, False)
    lvl = [(TX0-2.5, 48), (TX1, -.5), (TX0, 0)]; s.poly(lvl, '#cfe8f5', 'none', 0)
    s.line(TX0-52, P['tub_H']+4, TX1+52, P['tub_H']+4, INK, 5)
    for q in PCS: s.poly(section(q, [0, 2]), COL[KIND(q)], COL[KIND(q)], 1, op=.10)
    s.rect(P['rack_x0'], ZT-T, P['rack_x1'], ZT, COL['board']); s.rect(*[Q.BAR_X[0], P['cut_bar_top']-T, Q.BAR_X[1], P['cut_bar_top']], 'none', INK, 1, '4 3')
    for x, *_ in Q.TIES: s.rect(x-10, ZT if x < -200 else ZT-2*T, x+10, ZT+T if x < -200 else ZT-T, COL['board'])
    for x in (-180, 180): s.rect(x-11, 0, x+11, ZT-T, COL['pipe'])
    for x in (-180, 180): s.rect(x-22, 12.7, x+22, 25.4, COL['board']); s.rect(x-15, 25.4, x+15, 41, COL['board'], INK, 1)
    s.rect(-262, P['B_z']-8, 268, P['B_z']+8, COL['pipe']); s.rect(-262, P['FR_z']-8, 268, P['FR_z']+8, COL['pipe']); s.rect(-273, P['B_z']-11, -251, P['FR_z']+11, COL['pipe'])
    s.rect(-46, 200, -44, P['tub_H'], '#888', '#555', 1); s.text(-40, 296, 'air flap', 11.5, a='start')
    for x0, n in ((-234, 'air in'), (46, 'air out')): s.rect(x0, P['tub_H']+7, x0+168, P['tub_H']+77, '#eef1f4', INK, 1.5, '', 5); s.text(x0+84, P['tub_H']+24, n, 13)
    s.rect(-210, P['tub_H']+77, -90, P['tub_H']+102, '#444'); s.text(-150, P['tub_H']+85, '120 mm fan', 12, '#fff')
    g = ''.join(s.e); s.e = e; X0, Y0 = s.X(TX0), s.Y(0)
    s.add(f'<g transform="translate(0 {-20*s.k}) rotate({a} {X0} {Y0})">{g}</g>')
    s.rect(-300, -18, 300, -6, '#e4ded0'); s.text(355, -15.5, 'plywood', 11.5); s.rect(-202, -6, -158, 25, '#cdb98a'); s.rect(158, -6, 202, 57, '#cdb98a')
    s.rect(TX0, -6, TX0+45, 20, '#cdb98a'); s.rect(TX1-45, -6, TX1, 69, '#cdb98a'); s.text(TX1-22, 28, 'block', 11.5); s.text(224, 20, 'block', 11)
    s.poly([(-412, 6), (-408, -20), (408, -20), (412, 6)], 'none', '#444', 3, False); s.text(-345, -38, 'leak tray (1016 long)', 12, a='middle')
    s.dimv(20, 69, 330, '50 more at this end'); s.text(0, 462, 'FRONT VIEW. The whole tub tips 5 degrees so water runs to the pump corner (left, back).', 14, b=True)
    s.dimh(TX0, TX1, -62, '556 inside at the tub floor (664 outside at the rim)', -20, -11); s.text(0, -95, 'Pumps, float and probe sit in the back left corner, behind the plates (see plan view).', 12.5)
    s.save('2-front-view.svg')

def plan():
    s = Svg(-330, -262, 340, 262, 'Plan view: rack and pipes from above', 2)
    s.rect(TX0, TY0, TX1, TY1, '#f6fafc', INK, 2.5, '', 22)
    s.rect(P['rack_x0'], *[A[0], P['rack_x1'], A[1]], COL['board']); s.rect(P['rack_x0'], B[0], P['rack_x1'], B[1], COL['board']); s.rect(Q.BAR_X[0], CB[0], Q.BAR_X[1], CB[1], COL['board'])
    for x, y0, y1 in Q.TIES: s.rect(x-10, y0, x+10, y1, 'none', INK, 1, '5 3')
    for x, y in Q.CUP_HOLES: s.circ(x, y, 19, '#fff')
    for q in PCS: s.poly(section(q, [0, 1]), COL[KIND(q)], COL[KIND(q)], 1, op=.12)
    for x, y, h, w in Q.PINS: s.circ(x, y, 1.6, '#111' if h > 50 else '#fff', '#111', 1.2)
    for x, y in Q.LEGS: s.circ(x, y, 11, 'none', DIM, 1.5, '4 3')
    for y in P['B_ys']: s.rect(-262, y-8, 268, y+8, 'none', '#a9854a', 1, '3 3')
    for y, n in ((P['F_y'], 'F pipe (z 280)'), (P['R_y'], 'R pipe (z 280)')): s.rect(-262, y-8, 268, y+8, COL['pipe'], '#8d6d35', 1.2); s.text(200, y-3, n, 12)
    s.rect(-273, P['F_y0'], -251, P['R_y'], 'none', '#a9854a', 1.4, '6 3'); s.text(-262, -60, 'header, z 49', 11.5, '#8d6d35', rot=-90)
    s.rect(-249, 105, -168, 137, '#cfd6dc', '#445', 1, '', 3); s.text(-208, 117, 'hose', 11)
    for x0, x1, y0, y1, n in ((-248, -194, 147, 194, 'drain pump'), (-170, -96, 110, 176, 'wash pump')): s.rect(x0, y0, x1, y1, '#dfe5ea', '#445', 1.2, '', 8); s.text((x0+x1)/2, (y0+y1)/2-2, n, 11)
    s.circ(-182, 172, 9, '#fff', '#445'); s.text(-182, 150, 'float', 10.5)
    for x, y, t in ((-140, 0, '6 plates'), (105, 0, '6 bowls'), (-4, -147, '6 cups'), (105, 133, '18 cutlery: spoon, knife, fork, repeat')): s.text(x, y-2, t, 15, b=True)
    s.dimh(TX0, TX1, 232, '556 (tub floor)', TY1); s.dimv(TY0, TY1, 312, '410', TX1); s.dimh(P['rack_x0'], P['rack_x1'], -232, '535 rack', A[0]); s.dimv(A[0], A[1], -300, '127', P['rack_x0']); s.dimv(A[1], B[0], -300, '110 gap', P['rack_x0']); s.dimv(B[0], B[1], -300, '50', P['rack_x0'])
    s.text(0, 250, 'PLAN VIEW. Black dots: tall pins. White dots: short pins. Red dashes: legs underneath.', 13.5, b=True); s.save('3-plan-view.svg')

def boards():
    s = Svg(-300, -415, 330, 265, 'Rack boards with every hole', 2)
    X0 = P['rack_x0']; yA, yB, yC, yD, yE = 95, -10, -110, -205, -262
    s.text(0, 250, 'RACK BOARDS (make two sets). 1/2 in HDPE. Positions are in rack-holes.csv; the 1:1 paper templates are in templates.pdf.', 13.5, b=True)
    for nm, (y0, y1), oy in (('A', A, yA-A[0]), ('B', B, yB-B[0])):
        s.rect(X0, y0+oy, P['rack_x1'], y1+oy, COL['board']); s.text(X0+8, y1+oy+4, f'Board {nm}: 535 x {y1-y0}', 13.5, a='start', b=True)
        for x, y in Q.CUP_HOLES:
            if y0 < y < y1: s.circ(x, y+oy, 19, '#fff'); s.text(x, y+oy-2, '38', 11, DIM)
        for x, y, h, w in Q.PINS:
            if y0 < y < y1: s.circ(x, y+oy, 1.6, '#111' if h > 50 else '#fff', '#111', 1.2)
        for x, y in Q.LEGS + Q.TIE_BOLTS:
            if y0 < y < y1: s.circ(x, y+oy, 3.2, '#fff', DIM, 2)
        s.dimv(y0+oy, y1+oy, X0-14, None, X0)
    xs = [q[0] for q in Q.PINS if q[3] == 'plate front'][::2]; s.dimh(xs[0], xs[1], yA+127+16, '31', yA+90, 2); s.dimh(X0, xs[0], yA+127+16, f'{xs[0]-X0:.0f}', yA+90, 2)
    c = Q.CUP_HOLES; s.dimh(X0, c[0][0], yA-12, f'{c[0][0]-X0:.0f}', yA, -8); s.dimh(c[0][0], c[1][0], yA-12, '88 between cups', yA, -8)
    bx = [q[0] for q in Q.PINS if q[3] == 'bowl front'][::2]; s.dimh(bx[1], bx[2], yB-12, '46', yB, -8); s.dimh(X0, bx[0], yB-12, f'{bx[0]-X0:.0f}', yB, -8)
    for nm, oy, t in (('C', yC, 'Bar C: 356 x 50. 18 slots, each 4 holes of 1/4 in, 5.3 apart, on a 30 degree line'), ('D', yD, 'Foot D: 356 x 50. Same slots only 6 deep, plus one 1/8 in drain hole through each')):
        s.rect(Q.BAR_X[0], oy, Q.BAR_X[1], oy+50, COL['board']); s.text(X0+8, oy+56, t, 13.5, a='start', b=True)
        for k, x in enumerate(Q.CUT_X):
            for u in (-8, -2.7, 2.7, 8): s.circ(x+u*.5, oy+25+u*.866, 3.2, '#fff' if nm == 'C' else '#cfc6ae', INK, .9)
            if nm == 'D': s.circ(x, oy+25, 1.6, '#fff')
            else: s.text(x, oy+3, Q.CUT_ORDER[k % 3][0].upper(), 11, DIM)
        for x, y in Q.CUT_BOLTS: s.circ(x, y-CB[0]+oy, 3.2, '#fff', DIM, 2)
        s.dimv(oy, oy+50, Q.BAR_X[0]-14, None, Q.BAR_X[0])
    s.dimh(Q.BAR_X[0], Q.CUT_X[0], yC-10, f'{Q.CUT_X[0]-Q.BAR_X[0]:.0f}', yC, -8); s.dimh(Q.CUT_X[3], Q.CUT_X[4], yC-10, '17.4', yC, -8); s.dimh(Q.CUT_X[1], Q.CUT_X[2], yC-10, '34', yC, -8)
    y = yE
    for n, (x, y0, y1) in enumerate(Q.TIES):
        s.rect(X0, y, X0+(y1-y0), y+20, COL['board']); s.text(X0+(y1-y0)+8, y+7, f'Tie {n+1}: {y1-y0} x 20' + (' (goes on TOP of the boards)' if n == 0 else ' (under the boards)'), 13.5, a='start', b=True)
        hs = [b for a, b in Q.TIE_BOLTS + Q.CUT_BOLTS if a == x]
        for h in hs: s.circ(X0+h-y0, y+10, 3.2, '#fff', DIM, 2); s.text(X0+h-y0, y-9, f'{h-y0:.0f}', 11.5, DIM)
        y -= 42
    s.text(X0, y+2, 'Black dot: 1/8 in hole, tall pin.   White dot: 1/8 in hole, short pin.   Red circle: 1/4 in bolt hole.', 12.5, a='start')
    s.text(X0, y-14, 'Pins: plate/bowl tall 100 long (87 shows), plate back 40 long (27 shows), bowl back 60 long (47 shows), bowl toe 27 long (14 shows), cup 121 long (108 shows).', 12.5, a='start'); s.save('4-rack-boards.svg')

def cutplan():
    s = Svg(-20, -40, 640, 500, 'Cutting plan for one 24 x 18 in board', 1.7)
    s.rect(0, 0, 610, 457, '#faf8f1'); y = 457
    def strip(h, parts):
        nonlocal y; y -= h; x = 0
        for L, n in parts: s.rect(x, y, x+L, y+h, COL['board']); s.text(x+L/2, y+h/2-3, n, 13); x += L+3
        y -= 3
    strip(127, [(535, 'A  535 x 127')]); strip(50, [(535, 'B  535 x 50')]); strip(50, [(356, 'C  356 x 50'), (240, 'spare')]); strip(50, [(356, 'D  356 x 50'), (240, 'spare')])
    strip(20, [(192, 'tie 1  192 x 20'), (300, 'spare')]); strip(20, [(340, 'tie 2  340 x 20')]); strip(20, [(340, 'tie 3  340 x 20')]); strip(44, [(265, 'floor strip  265 x 44'), (265, 'floor strip  265 x 44')])
    s.text(305, y/2, 'spare: pump bracket, pads, switch fingers', 13)
    s.dimh(0, 610, 472, '610 (24 in)'); s.dimv(0, 457, 622, '457 (18 in)'); s.text(305, -28, 'CUTTING PLAN, one HDPE cutting board per rack. 3 mm allowed per saw cut.', 14, b=True); s.save('5-cutting-plan.svg')

def frame():
    s = Svg(-400, -330, 420, 330, 'Pipe frame', 1.7)
    s.text(0, 312, 'PIPE FRAME, opened out flat. Dry-fit everything; one stainless screw per joint. Nothing is glued, so it all comes apart to clean.', 13.5, b=True)
    ys = dict(F=P['F_y0'], **dict(zip(('B1', 'B2', 'B3'), P['B_ys'])), R=P['R_y'])
    s.rect(-273, ys['F'], -251, ys['R'], COL['pipe']); s.text(-291, -88, 'header: 3/4 in CPVC', 12.5, rot=-90)
    s.rect(-276, 90, -248, 152, '#c9b27c'); s.rect(-248, 107, -231, 135, '#c9b27c'); s.rect(-240, 105, -168, 137, '#cfd6dc', INK, 1.2, '', 3); s.text(-160, 118, 'hose from the wash pump, clamped over the feed tee (y = 121)', 12, a='start')
    n = Q.pipe_table()
    for k, y in ys.items():
        s.rect(-251, y-8, 268, y+8, COL['pipe']); s.rect(262, y-10, 280, y+10, '#c9b27c'); s.text(286, y-4, f"{k}: {len(n[k])} holes", 13, a='start', b=True)
        for x, a, d, w in n[k]: s.circ(x, y+6*np.cos(np.radians(a)), max(1, d*.7), '#fff', INK, .8)
        s.text(286, y-16, 'pull-off end cap' if k == 'B1' else '', 11.5, a='start')
    for y, t in ((ys['F'], 'riser: 3/4 in, from z 49 up to z 280, leaning 9 outwards'), (ys['R'], 'riser: 3/4 in, from z 49 up to z 280, straight up')): s.circ(-262, y, 13, '#c9b27c'); s.text(-240, y+(-24 if y < 0 else 17), t, 12, a='start')
    s.dimh(-262, 268, -240, '530, header centre to pipe end', -200); s.dimv(-147, -32, 385, '115'); s.dimv(-32, 32, 385, '64'); s.dimv(-199, -147, 385, '52'); s.dimv(32, 185, 385, '153'); s.text(200, 160, 'free ends of F and R hang from the tub rim by a cable tie', 11.5); s.text(-240, -172, 'saw 6 mm off the facing ends of this elbow and the B1 tee: they sit only 52 mm apart', 11.5, DIM, 'start')
    s.text(0, -285, '1/2 in CPVC spray pipes (15.9 outside). Holes drawn as seen from above. Positions and angles: pipe-holes.csv, or wrap the templates from templates.pdf round the pipe.', 12.5)
    s.text(0, -303, 'Every hole goes straight in, at right angles to the pipe wall. No slanted holes.', 12.5); s.save('6-pipe-frame.svg')

def lid():
    s = Svg(-420, -320, 420, 300, 'Lid', 1.6)
    s.rect(-332, -246-7, 332, 246-7, '#f3f6f8', INK, 2, '', 18); s.text(0, 275, 'LID from above. Two identical 11 x 6-5/8 x 2-3/4 in clear bins sit upside down on it, latched to their own lids.', 13.5, b=True)
    for x0, n in ((-234, 'IN'), (46, 'OUT')):
        s.rect(x0, -150, x0+168, 133, '#e4edf4', INK, 1.8, '', 8); s.rect(x0+34, 5, x0+134, 125, '#fff', DIM, 1.6, '6 4'); s.text(x0+84, 65, 'hole in lid', 12, DIM); s.text(x0+84, 50, '100 x 120', 12, DIM); s.text(x0+84, 138, n, 14, b=True)
        for a in (x0+15, x0+153):
            for b in (-140, 123): s.circ(a, b, 3, '#fff', INK)
    s.rect(-210, -145, -90, -25, '#d5d9dd', INK, 1.5); s.circ(-150, -85, 55); s.text(-150, -83, '120 mm fan', 12.5); s.text(-150, -98, 'blows down into the bin', 11.5)
    s.rect(80, -135, 180, -35, '#fff', INK, 1.5); s.text(130, -83, 'opening 100 x 100', 12.5); s.text(130, -98, 'in the top of the bin', 11.5)
    s.line(-45, -190, -45, 175, '#555', 3, '8 5'); s.text(-39, 180, 'silicone flap hangs 110 below the lid here', 12, a='start')
    for x in (-341, 341): s.rect(x-9, -24, x+9, 10, '#f0d9a8', INK, 1.5); s.text(x+(-14 if x < 0 else 14), -2, 'lid', 12, a='end' if x < 0 else 'start'); s.text(x+(-14 if x < 0 else 14), -15, 'switch', 12, a='end' if x < 0 else 'start')
    s.dimh(-332, 332, -275, '664 over the rim', -253); s.dimh(-45, 0, -205, '45'); s.dimh(-150, 0, -225, '150', -25); s.dimh(0, 130, -225, '130', -35)
    s.text(0, -308, 'The holes in the lid are at the back, which is the low side, so splashed water runs back into the tub. The fan never sits over a hole.', 12.5); s.save('7-lid.svg')

def wiring():
    s = Svg(0, 0, 900, 640, 'Wiring diagram', 1.35)
    R, K, S_, V = '#c0392b', '#222', '#2f6fb3', '#c77d11'
    def box(x, y, w, h, t, sub='', f='#f4f6f8'):
        s.rect(x, y, x+w, y+h, f, INK, 1.8, '', 6); s.text(x+w/2, y+h-16, t, 14.5, b=True)
        for i, l in enumerate(sub.split('|') if sub else []): s.text(x+w/2, y+h-31-i*13, l, 12)
    def wire(pts, c, w=2.4): s.poly(pts, 'none', c, w, False)
    s.text(450, 618, 'WIRING. Everything is 12 V or less. The mains brick stays outside, away from the sink, on a GFCI outlet.', 15, b=True)
    box(20, 480, 140, 80, 'Power brick', '12 V, 8.5 A|outside the machine'); box(195, 500, 90, 50, 'Fuse', '7.5 A'); wire([(160, 525), (195, 525)], R, 4)
    wire([(285, 525), (850, 525)], R, 4); s.text(330, 532, '+12 V (screw strip)', 13, R, 'start')
    box(300, 420, 105, 70, 'Lid switch 1', 'NO contact'); box(425, 420, 105, 70, 'Lid switch 2', 'NO contact'); wire([(315, 525), (315, 490)], R); wire([(405, 455), (425, 455)], R); wire([(530, 455), (570, 455)], R)
    box(570, 400, 190, 95, 'Master relay (car type)', '86 coil in, 85 to ground|30 from +12 V|87 to MOTOR POWER', '#fdf0e2'); wire([(665, 525), (665, 495)], R, 4)
    wire([(760, 440), (820, 440), (820, 375), (300, 375)], V, 4); s.text(790, 382, 'MOTOR POWER: dead whenever the lid is off, whatever the software does', 13, V, 'end')
    box(300, 240, 300, 100, '4-relay board (12 V coils)', 'COM of all four to MOTOR POWER|DC+ to +12 V, DC- to ground|all four jumpers on H (high trigger)'); wire([(330, 375), (330, 340)], V, 4)
    for i, (n, sub) in enumerate((('Wash pump', 'Rule 27DA, 3.7 A'), ('Drain pump', 'small 12 V'), ('Rinse pump', 'small 12 V'), ('Fan', '120 mm, 0.3 A'))):
        x = 300+i*150; box(x, 95, 130, 62, n, sub, '#e8f3ec'); wire([(330+i*80, 240), (330+i*80, 205-i*9), (x+65, 205-i*9), (x+65, 157)], V, 3 if i else 4); s.text(334+i*80, 226, f'NO{i+1}', 11.5, V, 'start'); wire([(x+30, 95), (x+30, 55)], K, 3); s.text(x+100, 78, 'diode', 11)
    wire([(90, 480), (90, 55), (850, 55)], K, 4); s.text(470, 38, 'GROUND (screw strip): minus of brick, Uno, relay board (DC-), master relay (85), sensor, probe and all motors. Button, float, button light and buzzer: shield GND screws', 13)
    box(20, 95, 235, 330, 'Arduino Uno + screw shield', '')
    pins = [('VIN', '+12 V after the fuse', R), ('GND', 'ground', K), ('5V', 'probe +', R), ('D2', 'START button to GND', S_), ('D3', 'float switch to GND', S_), ('D4', 'temperature probe data', S_), ('D5', 'relay IN1: wash', S_), ('D6', 'relay IN2: drain', S_), ('D7', 'relay IN3: rinse', S_), ('D8', 'relay IN4: fan', S_), ('D9', 'button ring light +', S_), ('D10', 'buzzer +', S_), ('A0', 'voltage sensor S', S_)]
    for i, (p, t, c) in enumerate(pins): s.text(34, 385-i*22, p, 13, c, 'start', b=True); s.text(72, 385-i*22, t, 12, a='start')
    wire([(255, 290), (300, 290)], S_, 2); s.text(278, 296, 'D5-D8', 11, S_)
    box(640, 240, 220, 100, 'Voltage sensor (0-25 V)', '+ to lid switch 2 output (relay 86)|S to Uno A0, - to ground|reads the lid switches directly'); wire([(550, 455), (550, 352), (700, 352), (700, 340)], R)
    s.text(450, 14, 'Diodes: one 1N5408 across each motor and across the master relay coil, stripe to the + side. Use the 16 gauge wire for every +12 V, ground and motor wire.', 12.5); s.save('8-wiring.svg')

def tables():
    with open(os.path.join(OUT, 'rack-holes.csv'), 'w') as f:
        f.write('board,hole,from_left_end_mm,from_front_edge_mm,drill,pin_length_mm\n'); x0 = P['rack_x0']; R = []
        for bd, (y0, y1) in (('A', A), ('B', B)):
            R += [(bd, w, x-x0, y-y0, '1/8 in', round(h+T)) for x, y, h, w in Q.PINS if y0 < y < y1]
            R += [(bd, 'cup hole', x-x0, y-y0, '1-1/2 in hole saw', '') for x, y in Q.CUP_HOLES if y0 < y < y1]
            R += [(bd, 'leg bolt', x-x0, y-y0, '1/4 in', '') for x, y in Q.LEGS if y0 < y < y1] + [(bd, 'tie bolt', x-x0, y-y0, '1/4 in', '') for x, y in Q.TIE_BOLTS if y0 < y < y1]
        for bd in 'CD':
            R += [(bd, f'slot {k+1} centre ({Q.CUT_ORDER[k%3]})', x-Q.BAR_X[0], 25, '4 x 1/4 in', '') for k, x in enumerate(Q.CUT_X)] + [(bd, 'long bolt', x-Q.BAR_X[0], y-CB[0], '1/4 in', '') for x, y in Q.CUT_BOLTS]
        for r in sorted(R, key=lambda r: (r[0], r[1].split(' centre')[0] if 'slot' not in r[1] else 'slot', r[2], r[3])): f.write(f'{r[0]},{r[1]},{r[2]:.1f},{r[3]:.1f},{r[4]},{r[5]}\n')
    with open(os.path.join(OUT, 'pipe-holes.csv'), 'w') as f:
        f.write('pipe,from_header_centre_mm,angle_deg,mm_round_the_pipe,drill,washes\n')
        for k, hs in Q.pipe_table().items():
            for x, a, d, w in hs: f.write(f'{k},{x+262:.1f},{a},{np.radians(a)*P["pipe_od"]/2:.1f},{ {1.59:"1/16 in", 3.18:"1/8 in"}[d]},{w}\n')

def templates():
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    W, H = 279.4, 215.9; c = canvas.Canvas(os.path.join(OUT, 'templates.pdf'), pagesize=(W*mm, H*mm)); SPAN = 240
    def page(title, n, N, note):
        c.setFont('Helvetica-Bold', 11); c.drawString(15*mm, (H-12)*mm, f'{title}   sheet {n} of {N}'); c.setFont('Helvetica', 8.5); c.drawString(15*mm, (H-17)*mm, note)
        c.setLineWidth(.8); c.line(15*mm, 8*mm, 115*mm, 8*mm); [c.line(x*mm, 6*mm, x*mm, 10*mm) for x in (15, 115)]; c.drawString(118*mm, 7*mm, 'This line must measure 100 mm. Print at 100 %, not "fit to page".')
    def tile(title, L, note, draw):
        N = int(np.ceil(L/SPAN))
        for n in range(N):
            page(title, n+1, N, note); c.saveState(); cp = c.beginPath(); cp.rect(12*mm, 12*mm, (SPAN+12)*mm, (H-32)*mm); c.clipPath(cp, stroke=0)
            c.translate((18-n*SPAN)*mm, 0); draw(); c.setDash(2, 2); c.setLineWidth(.4)
            for x in (n*SPAN, (n+1)*SPAN): c.line(x*mm, 14*mm, x*mm, (H-21)*mm); c.setFont('Helvetica', 7); c.drawString((x+1)*mm, 15*mm, f'join {x:.0f}')
            c.restoreState(); c.showPage()
    def dot(x, y, r, t='', tall=False):
        c.setLineWidth(.5); c.circle(x*mm, y*mm, r*mm, fill=0); c.line((x-r-1.2)*mm, y*mm, (x+r+1.2)*mm, y*mm); c.line(x*mm, (y-r-1.2)*mm, x*mm, (y+r+1.2)*mm)
        if t: c.setFont('Helvetica', 6); c.drawString((x+r+.8)*mm, (y+r)*mm, t)
    def board(nm, y0, y1):
        def f():
            c.setLineWidth(1); c.rect(0, 30*mm, 535*mm, (y1-y0)*mm); X = -P['rack_x0']; Y = 30-y0
            for x, y, h, w in Q.PINS:
                if y0 < y < y1: dot(x+X, y+Y, 1.6, f'{h+T:.0f}')
            for x, y in Q.CUP_HOLES:
                if y0 < y < y1: dot(x+X, y+Y, 19, 'hole saw 1-1/2')
            for x, y in Q.LEGS + Q.TIE_BOLTS:
                if y0 < y < y1: dot(x+X, y+Y, 3.2, '1/4')
        return f
    tile('Board A', 535, 'Seen from above. Small number = pin length in mm (1/8 in holes). FRONT edge is at the bottom, PUMP end is on the left.', board('A', *A)); tile('Board B', 535, 'Seen from above. Small number = pin length in mm (1/8 in holes). FRONT edge is at the bottom, PUMP end is on the left.', board('B', *B))
    def bar():
        c.setLineWidth(1); c.rect(0, 30*mm, 356*mm, 50*mm)
        for k, x in enumerate(Q.CUT_X):
            for u in (-8, -2.7, 2.7, 8): dot(x-Q.BAR_X[0]+u*.5, 55+u*.866, .4)
            c.setFont('Helvetica', 7); c.drawCentredString((x-Q.BAR_X[0])*mm, 38*mm, Q.CUT_ORDER[k % 3])
        for x, y in Q.CUT_BOLTS: dot(x-Q.BAR_X[0], y-CB[0]+30, 3.2, '1/4')
    tile('Bar C and foot D (print twice)', 356, 'Bar C: drill the four dots of each slot 1/4 in right through, then clean up with a knife. Foot D: same dots only 6 mm deep, then 1/8 in through the middle.', bar)
    circ = np.pi*P['pipe_od']; y = {}
    def wrap(names):
        def f():
            for i, k in enumerate(names):
                b = 25+i*(circ+8); c.setLineWidth(.8); c.rect(0, b*mm, 540*mm, circ*mm); c.setFont('Helvetica-Bold', 8)
                for x in (20, 260): c.drawString(x*mm, (b+circ-4)*mm, f'{k}: THIS LONG EDGE = 0 deg = side of the pipe facing the BACK of the tub'); c.drawString(x*mm, (b+circ/2-6)*mm, f'{k}: wrap from the top edge, over the TOP of the pipe, towards the FRONT')
                c.setLineWidth(2); c.line(530*mm, b*mm, 530*mm, (b+circ)*mm); c.setFont('Helvetica-Bold', 8); c.saveState(); c.translate(528*mm, (b+8)*mm); c.rotate(90); c.drawString(0, 0, 'FAR END OF PIPE HERE'); c.restoreState()
                for x, a, d, w in Q.pipe_table()[k]: dot(x+262, b+circ-np.radians(a % 360)*P['pipe_od']/2, .4, f"{'1/8' if d > 2 else ''}")
        return f
    note = 'PRINT SIDE OUT, header end on the LEFT. Line up the bold line with the FAR END of the pipe (the left end reaches past the pipe, to the header centre). Unmarked dots 1/16 in.'
    tile('Pipes B1, B2, B3', 540, note, wrap(['B1', 'B2', 'B3'])); tile('Pipes F, R', 540, note, wrap(['F', 'R'])); c.save()

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (end_view, side_view, plan, boards, cutplan, frame, lid, wiring, tables, templates): f()
    print('wrote', sorted(os.listdir(OUT)))
