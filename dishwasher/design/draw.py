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
    s.line(TY0-30, P['tub_H']+4, TY1+30, P['tub_H']+4, INK, 4); s.text(-24, P['tub_H']+12, 'lid', 13)
    for q in PCS:
        if q.kind == 'plate' and q.i or q.kind == 'bowl' and q.i or q.kind == 'cup' and q.i: continue
        if KIND(q) == 'cutlery' and q.i: continue
        s.poly(section(q, [1, 2]), COL[KIND(q)], COL[KIND(q)], 1.2, op=.12)
    import jets as J; S = J.Scene(); done = set()
    for h in Q.all_holes():
        key = (h[4].rstrip('0123456789 ') if 'cutlery' in h[4] else h[4].split()[0]+h[4][-3:], h[0], h[2])
        if key in done: continue
        done.add(key); o, d = S.nozzle(h[0], h[1], h[2]); v = 4.1 if h[0][0] == 'B' else 3.5; c = S.cast(o, d, v)
        t = np.linspace(0, c[3]/v/1000, 9); s.poly([(o[1]+d[1]*v*1000*q, o[2]+d[2]*v*1000*q-4905*q*q) for q in t], 'none', COL['water'], 1.4, False)
    for y0, y1, z0, z1, n in ((*A, ZT-T, ZT, 'A'), (*B, ZT-T, ZT, 'B'), (*CB, P['cut_bar_top']-T, P['cut_bar_top'], 'C'), (*CB, P['cut_foot'], P['cut_foot']+T, 'D')):
        s.rect(y0, z0, y1, z1, COL['board']); s.text(y1-5, z0+3.5, n, 12, b=True)
    s.rect(-97, ZT-2*T, 158, ZT-T, COL['board'], INK, 1, '5 3'); s.rect(127, P['cut_foot']-T, 139, P['cut_foot'], COL['board']); s.rect(110, P['cut_foot']+T, 156, ZT-2*T, COL['board'], INK, 1, '5 3')
    s.rect(-150, 2.5, 100, 2.5+T, COL['board'], INK, 1, '5 3'); s.rect(-158, 2.5+T, 42, 28.5+T, COL['board'], INK, 1, '5 3')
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
    for x, *_ in Q.TIES: s.rect(x-10, ZT-2*T, x+10, ZT-T, COL['board'])
    for x in (-180, 180): s.rect(x-11, 0, x+11, ZT-T, COL['pipe'])
    for m in (-1, 1): s.rect(m*147, 2.5, m*197, 15.2, COL['board']); s.rect(m*147, 15.2, m*159.7, 41, COL['board'], INK, 1)
    s.rect(-300, -12, 300, 0, '#e4ded0'); s.text(250, -9.5, 'plywood', 11)
    s.rect(-262, P['B_z']-8, 268, P['B_z']+8, COL['pipe']); s.rect(-262, P['FR_z']-8, 268, P['FR_z']+8, COL['pipe']); s.rect(-273, P['B_z']-11, -251, P['FR_z']+11, COL['pipe'])
    s.rect(-46, 200, -44, P['tub_H'], '#888', '#555', 1); s.text(-40, 296, 'air flap', 11.5, a='start')
    for x0, n in ((-234, 'air in'), (46, 'air out')): s.rect(x0, P['tub_H']+7, x0+168, P['tub_H']+77, '#eef1f4', INK, 1.5, '', 5); s.text(x0+84, P['tub_H']+24, n, 13)
    s.rect(-210, P['tub_H']+77, -90, P['tub_H']+102, '#444'); s.text(-150, P['tub_H']+85, '120 mm fan', 12, '#fff')
    g = ''.join(s.e); s.e = e; X0, Y0 = s.X(TX0), s.Y(0)
    s.add(f'<g transform="translate(0 {-20*s.k}) rotate({a} {X0} {Y0})">{g}</g>')
    s.poly([(-292, -12), (-248, -12), (-248, 11), (-292, 7)], '#cdb98a'); s.poly([(248, -12), (292, -12), (292, 59), (248, 55)], '#cdb98a'); s.text(270, 18, 'foot', 11.5)
    s.poly([(-412, 12), (-408, -14), (408, -14), (412, 12)], 'none', '#444', 3, False); s.text(-345, -32, 'leak tray (1016 long)', 12, a='middle')
    s.dimv(9, 57, 330, '48 more here'); s.text(0, 462, 'FRONT VIEW. The whole tub tips 5 degrees so water runs to the pump corner (left, back).', 14, b=True)
    s.dimh(TX0, TX1, -58, '556 inside at the tub floor (664 outside at the rim)', -16, -11); s.text(0, -95, 'Pumps, float and probe sit in the back left corner, behind the plates (see plan view).', 12.5)
    s.save('2-front-view.svg')

def plan():
    s = Svg(-330, -262, 340, 262, 'Plan view: rack and pipes from above', 2)
    s.rect(TX0, TY0, TX1, TY1, '#f6fafc', INK, 2.5, '', 22)
    s.rect(P['rack_x0'], *[A[0], P['rack_x1'], A[1]], COL['board']); s.rect(P['rack_x0'], B[0], P['rack_x1'], B[1], COL['board']); s.rect(Q.BAR_X[0], CB[0], Q.BAR_X[1], CB[1], COL['board'])
    for x, y0, y1 in Q.TIES: s.rect(x-10, y0, x+10, y1, 'none', INK, 1, '5 3')
    for x, y in Q.CUP_HOLES: s.circ(x, y, 19, '#fff')
    for q in PCS: s.poly(section(q, [0, 1]), COL[KIND(q)], COL[KIND(q)], 1, op=.12)
    for x, y, h, w in Q.PINS: s.circ(x, y, 1.6, '#111', '#111', 1.2)
    for x, y in Q.LEGS: s.circ(x, y, 11, 'none', DIM, 1.5, '4 3')
    for x in Q.NOTCHES: s.circ(x, P['gapA'], 5.2, '#fff', INK, 1); s.circ(x, P['gapB'], 5.2, '#fff', INK, 1)
    for m in (-1, 1): s.rect(m*147, -150, m*197, 100, 'none', DIM, .8, '2 3'); s.rect(m*147, -158, m*159.7, 42, 'none', DIM, .8, '2 3')
    for y in P['B_ys']: s.rect(-262, y-8, 268, y+8, 'none', '#a9854a', 1, '3 3')
    for y, n in ((P['F_y'], 'F pipe (z 280)'), (P['R_y'], 'R pipe (z 280)')): s.rect(-262, y-8, 268, y+8, COL['pipe'], '#8d6d35', 1.2); s.text(200, y-3, n, 12)
    s.rect(-273, P['F_y'], -251, P['R_y'], 'none', '#a9854a', 1.4, '6 3'); s.text(-262, -60, 'header, z 49', 11.5, '#8d6d35', rot=-90)
    s.rect(-249, 98, -168, 130, '#cfd6dc', '#445', 1, '', 3); s.text(-208, 110, 'hose', 11)
    for x0, x1, y0, y1, n in ((-248, -194, 138, 185, 'drain pump'), (-170, -96, 112, 172, 'wash pump')): s.rect(x0, y0, x1, y1, '#dfe5ea', '#445', 1.2, '', 8); s.text((x0+x1)/2, (y0+y1)/2-2, n, 11)
    s.circ(-182, 163, 9, '#fff', '#445'); s.text(-182, 141, 'float', 10.5)
    for x, y, t in ((-140, 0, '6 plates'), (105, 0, '6 bowls'), (-4, -147, '6 cups'), (105, 133, '18 cutlery: spoon, knife, fork, repeat')): s.text(x, y-2, t, 15, b=True)
    s.dimh(TX0, TX1, 232, '556 (tub floor)', TY1); s.dimv(TY0, TY1, 312, '410', TX1); s.dimh(P['rack_x0'], P['rack_x1'], -232, '535 rack', A[0]); s.dimv(A[0], A[1], -300, '127', P['rack_x0']); s.dimv(A[1], B[0], -300, '110 gap', P['rack_x0']); s.dimv(B[0], B[1], -300, '50', P['rack_x0'])
    s.text(0, 250, 'PLAN VIEW. Black dots: pins. White rings on the board edges: notches. Red dashes: legs and stand underneath.', 13.5, b=True); s.save('3-plan-view.svg')

def boards():
    s = Svg(-300, -150, 330, 305, 'Rack boards with every hole', 2); X0 = P['rack_x0']
    s.text(0, 288, 'RACK BOARDS, as they lie on the cutting board. Drill everything through both boards at once, then saw. 1/2 in HDPE.', 13.5, b=True)
    off = {'A': 95, 'B': 95, 'C': -165}; L = {n: q for n, *q in Q.LAYOUT if len(n) == 1}
    for n in 'ABC':
        x, y, l, w = L[n]; s.rect(X0+x, y+off[n], X0+x+l, y+w+off[n], COL['board'])
    s.text(X0+520, 95+8, 'A', 15, b=True); s.text(X0+520, 95+165, 'B', 15, b=True); s.line(X0-8, 222, X0+543, 222, DIM, 1.6, '9 5'); s.text(X0+546, 219, 'saw here', 11.5, DIM, 'start')
    s.text(X0, 70, 'Bars C and D: the same strip twice. 18 slots, each three 5/16 in holes, 7.3 apart, on a 30 degree line. Right through both.', 13.5, a='start', b=True)
    for x, y, d, w in Q.board_holes():
        if y > 230: continue
        s.circ(X0+x, y+(95 if y < 180 else -165), d/2, '#111' if d < 4 else '#fff', DIM if 'bolt' in w or 'rope' in w else INK, 1.8 if 6 < d < 7 else 1)
        if 'slot' in w and abs(y-205) < 1: s.text(X0+x, 19, w[0].upper(), 11, DIM)
        if d == 38: s.text(X0+x, y+93, '38', 11, DIM)
        if 'rope' in w: s.text(X0+x+(6 if x < 100 else -6), y+(98 if y < 60 else 92), 'rope', 10, DIM, 'start' if x < 100 else 'end')
    s.dimv(95, 222, X0-14, '127', X0); s.dimv(222, 272, X0-14, '50', X0); s.dimv(15, 65, X0-14, '50', X0)
    n = Q.NOTCHES; q = lambda x: x
    s.dimh(X0, n[0], 277, f'{n[0]-X0:.0f}', 222); s.dimh(n[1], n[2], 277, '31', 222); s.dimh(n[6], n[7], 277, '46', 222)
    y = -40; s.text(X0, y+28, 'Ties: two per rack, 255 x 20. They go UNDER the boards.', 13.5, a='start', b=True); s.rect(X0, y, X0+255, y+20, COL['board'])
    for b in sorted(b for a, b in Q.TIE_BOLTS+Q.CUT_BOLTS if a == -34): s.circ(X0+b+97, y+10, 3.2, '#fff', DIM, 2); s.text(X0+b+97, y-9, f'{b+97:.0f}', 11.5, DIM)
    s.text(X0, -78, 'Black dot: 1/8 in, one pin, always 121 long (108 shows). Red ring: 1/4 in. Large: 1-1/2 in hole saw.', 12.5, a='start')
    s.text(X0, -94, 'Holes on the saw line: 13/32 in. Sawing through them leaves a half-round notch in A and in B. Every plate and bowl rim sits in a pair.', 12.5, a='start')
    s.text(X0, -110, 'Print the full-size paper version from templates-one-sheet.pdf (copy shop) or templates.pdf (home printer).', 12.5, a='start'); s.save('4-rack-boards.svg')

def cutplan():
    s = Svg(-20, -40, 640, 500, 'Cutting plan for one 24 x 18 in board', 1.7); s.rect(0, 0, 610, 457, '#faf8f1')
    for n, x, y, l, w in Q.LAYOUT: s.rect(x, y, x+l, y+w, COL['board']); s.text(x+l/2, y+w/2-3, f'{n}  {l} x {w}', 13 if w > 12 else 10)
    s.text(305, 400, 'spare: switch blocks, switch fingers, spacers', 13); s.text(305, 380, 'Floor strips: one from each board. Rails: both from the first board.', 13)
    s.dimh(0, 610, 472, '610 (24 in)'); s.dimv(0, 457, 622, '457 (18 in)'); s.text(305, -28, 'CUTTING PLAN, one HDPE cutting board per rack. 3 mm allowed per saw cut, except between A and B.', 14, b=True); s.save('5-cutting-plan.svg')

def frame():
    s = Svg(-400, -330, 420, 330, 'Pipe frame', 1.7)
    s.text(0, 312, 'PIPE FRAME, opened out flat. Dry-fit everything; one stainless screw per joint. Nothing is glued, so it all comes apart to clean.', 13.5, b=True)
    ys = dict(F=P['F_y'], **dict(zip(('B1', 'B2', 'B3'), P['B_ys'])), R=P['R_y'])
    s.rect(-273, ys['F'], -251, ys['R'], COL['pipe']); s.text(-291, -88, 'header: 3/4 in CPVC', 12.5, rot=-90)
    s.rect(-276, 83, -248, 145, '#c9b27c'); s.rect(-248, 100, -231, 128, '#c9b27c'); s.rect(-240, 98, -168, 130, '#cfd6dc', INK, 1.2, '', 3); s.text(-160, 111, 'hose from the wash pump, clamped over the feed tee (62 from the back elbow)', 12, a='start')
    n = Q.pipe_table()
    for k, y in ys.items():
        s.rect(-251, y-8, 268, y+8, COL['pipe']); s.rect(262, y-10, 280, y+10, '#c9b27c'); s.text(286, y-4, f"{k}: {len(n[k])} holes", 13, a='start', b=True)
        for x, a, d, w in n[k]: s.circ(x, y+6*np.cos(np.radians(a)), max(1, d*.7), '#fff', INK, .8)
        s.text(286, y-16, 'pull-off end cap' if k == 'B1' else '', 11.5, a='start')
    for y, t in ((ys['F'], 'riser: 3/4 in, from z 49 up to z 280, straight up'), (ys['R'], 'riser: 3/4 in, from z 49 up to z 280, straight up')): s.circ(-262, y, 13, '#c9b27c'); s.text(-240, y+(-24 if y < 0 else 17), t, 12, a='start')
    s.dimh(-262, 268, -250, '530, header centre to pipe end', -209); s.dimv(-147, -32, 385, '115'); s.dimv(-32, 32, 385, '64'); s.dimv(-208, -147, 385, '61'); s.dimv(32, 176, 385, '144'); s.text(200, 151, 'free ends of F and R hang from the tub rim by a cable tie', 11.5); s.text(-240, -176, 'saw 4 mm off this side of the B1 tee: it sits only 61 mm from the elbow', 11.5, DIM, 'start')
    s.text(0, -285, '1/2 in CPVC spray pipes (15.9 outside). Holes drawn as seen from above. Positions and angles: pipe-holes.csv, or wrap the paper templates round the pipe.', 12.5)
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
    wire([(285, 525), (850, 525)], R, 4); s.text(330, 532, '+12 V (connector A)', 13, R, 'start'); s.text(177, 535, 'F', 13, R, b=True)
    box(300, 420, 105, 70, 'Lid switch 1', 'NO contact'); box(425, 420, 105, 70, 'Lid switch 2', 'NO contact'); wire([(315, 525), (315, 490)], R); wire([(405, 455), (425, 455)], R); wire([(530, 455), (570, 455)], R)
    box(570, 400, 190, 95, 'Master relay (car type)', '86 coil in, 85 to ground|30 from +12 V|87 to MOTOR POWER', '#fdf0e2'); wire([(665, 525), (665, 495)], R, 4)
    wire([(760, 440), (820, 440), (820, 375), (300, 375)], V, 4); s.text(790, 382, 'MOTOR POWER (connector B): dead whenever the lid is off, whatever the software does', 13, V, 'end')
    box(300, 240, 300, 100, '4-relay board (12 V coils)', 'COM of all four to MOTOR POWER|DC+ to +12 V, DC- to ground|all four jumpers on H (high trigger)'); wire([(330, 375), (330, 340)], V, 4)
    for i, (n, sub) in enumerate((('Wash pump', 'Rule 27DA, 3.7 A'), ('Drain pump', 'small 12 V'), ('Rinse pump', 'small 12 V'), ('Fan', '120 mm, 0.3 A'))):
        x = 300+i*150; box(x, 95, 130, 62, n, sub, '#e8f3ec'); wire([(330+i*80, 240), (330+i*80, 205-i*9), (x+65, 205-i*9), (x+65, 157)], V, 3 if i else 4); s.text(334+i*80, 226, f'NO{i+1}', 11.5, V, 'start'); wire([(x+30, 95), (x+30, 55)], K, 3); s.text(x+100, 78, 'diode' if i == 0 else '', 11)
    wire([(90, 480), (90, 55), (850, 55)], K, 4); s.text(470, 38, 'GROUND (connectors C and D, linked): brick, Uno, relay board DC-, master relay 85, pumps (through T at the tub), fan. Every small part has its own GND screw on the shield', 13)
    box(20, 95, 235, 330, 'Arduino Uno + screw shield', '')
    pins = [('VIN', '+12 V after the fuse', R), ('GND', 'ground', K), ('5V', 'probe +', R), ('D2', 'START button to GND', S_), ('D3', 'float switch to GND', S_), ('D4', 'temperature probe data', S_), ('D5', 'relay IN1: wash', S_), ('D6', 'relay IN2: drain', S_), ('D7', 'relay IN3: rinse', S_), ('D8', 'relay IN4: fan', S_), ('D9', 'button ring light +', S_), ('D10', 'buzzer +', S_), ('A0', 'voltage sensor S', S_)]
    for i, (p, t, c) in enumerate(pins): s.text(34, 385-i*22, p, 13, c, 'start', b=True); s.text(72, 385-i*22, t, 12, a='start')
    wire([(255, 290), (300, 290)], S_, 2); s.text(278, 296, 'D5-D8', 11, S_)
    box(640, 240, 220, 100, 'Voltage sensor (0-25 V)', 'input + from connector E (lid switch 2, relay 86)|signal to A0, ground to a shield GND screw|leave its input GND screw empty'); wire([(550, 455), (550, 352), (700, 352), (700, 340)], R)
    s.text(450, 14, 'Two diodes, stripe to +: one across the wash pump, one across the master relay coil. 16 gauge wire for every +12 V, ground and motor wire, red tape on both ends of every +.', 12.5); s.save('8-wiring.svg')

def tables():
    DR = {3.2: '1/8 in', 6.4: '1/4 in', 38: '1-1/2 in hole saw', P['notch_d']: '13/32 in', Q.SLOT_D: '5/16 in'}
    with open(os.path.join(OUT, 'rack-holes.csv'), 'w') as f:
        f.write('part,hole,from_left_end_mm,from_front_edge_mm,drill\n')
        for x, y, d, w in sorted(Q.board_holes(), key=lambda h: (h[1] > 178, h[1] > 231, h[3], h[0], h[1])):
            n, y0 = ('A and B, before sawing', 0) if y < 178 else ('bar C', 180) if y < 231 else ('bar D', 233)
            f.write(f'"{n}",{w},{x:.1f},{y-y0:.1f},{DR[d]}\n')
    with open(os.path.join(OUT, 'pipe-holes.csv'), 'w') as f:
        f.write('pipe,from_header_centre_mm,angle_deg,mm_from_underside_up_the_back,drill,washes\n')
        for k, hs in Q.pipe_table().items():
            for x, a, d, w in hs: f.write(f'{k},{x+262:.1f},{a},{np.radians((a+90) % 360)*P["pipe_od"]/2:.1f},{ {1.59:"1/16 in", 3.18:"1/8 in"}[d]},{w}\n')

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
    def ab(Y=15):
        c.setLineWidth(1); c.rect(0, Y*mm, 535*mm, 177*mm); c.setDash(6, 3); c.line(0, (Y+127)*mm, 535*mm, (Y+127)*mm); c.setDash(); c.setFont('Helvetica-Bold', 8)
        for x in (92, 325): c.drawString(x*mm, (Y+(117 if x < 200 else 121))*mm, 'SAW LINE between A and B. Drill first, saw last')
        for x, y, d, w in Q.board_holes():
            if y < 178: dot(x, y+Y, d/2, {'cup hole': 'hole saw 1-1/2', 'notch': '13/32', 'rope hole': 'rope 1/4'}.get(w, '1/4' if d > 6 else ''))
    def bar(Y=138, n=1):
        for k in range(n):
            y1 = Y+k*53-180-k*53; c.setLineWidth(1); c.rect(0, (Y+k*53)*mm, 356*mm, 50*mm)
            for x, y, d, w in Q.board_holes():
                if 178 < y < 231:
                    if 'slot' in w: dot(x, y+Y-180+k*53, .4)
                    else: dot(x, y+Y-180+k*53, d/2, '1/4')
                    if 'slot' in w and abs(y-205) < 1: c.setFont('Helvetica', 7); c.drawCentredString(x*mm, (Y+3+k*53)*mm, w.split()[0])
    circ = np.pi*P['pipe_od']
    def strips(names, Y=15):
        for i, k in enumerate(names):
            b = Y+i*(circ+8); c.setLineWidth(.8); c.rect(0, b*mm, 540*mm, circ*mm); c.setFont('Helvetica-Bold', 7)
            for x in (22, 262): c.drawString(x*mm, (b+circ-2.6)*mm, f'{k}: THIS LONG EDGE runs along the UNDERSIDE of the pipe. The paper goes up the BACK first, over the TOP, down the FRONT')
            c.setLineWidth(.25); c.setFont('Helvetica', 6)
            for q, t in ((1, 'BACK'), (2, 'TOP'), (3, 'FRONT')): c.setDash(1, 3); c.line(0, (b+circ*(1-q/4))*mm, 530*mm, (b+circ*(1-q/4))*mm); c.setDash(); c.drawString(514*mm, (b+circ*(1-q/4)+.6)*mm, t); c.drawString(2*mm, (b+circ*(1-q/4)+.6)*mm, t)
            c.setLineWidth(2); c.line(530*mm, b*mm, 530*mm, (b+circ)*mm); c.setFont('Helvetica-Bold', 7); c.saveState(); c.translate(538*mm, (b+6)*mm); c.rotate(90); c.drawString(0, 0, 'FAR END OF PIPE at the line'); c.restoreState()
            for x, a, d, w in Q.pipe_table()[k]: dot(x+262, b+circ-np.radians((a+90) % 360)*P['pipe_od']/2, .4, '1/8' if d > 2 else '')
    nb = 'Seen from above. FRONT edge at the bottom, PUMP end on the left. Unmarked holes 1/8 in. Drill through both boards, then saw.'
    np_ = 'PRINT SIDE OUT, header end on the LEFT. Bold line at the FAR END of the pipe (the left end reaches past the pipe, to the header centre). Unmarked dots 1/16 in.'
    tile('Boards A and B', 535, nb, ab)
    tile('Bars C and D (top), pipes F and R', 540, np_, lambda: (bar(138), strips(['F', 'R'], 17)))
    tile('Pipes B1, B2, B3', 540, np_, lambda: strips(['B1', 'B2', 'B3'])); c.save()
    # everything on one 24 x 36 in sheet for a copy shop
    W, H = 609.6, 914.4; c = canvas.Canvas(os.path.join(OUT, 'templates-one-sheet.pdf'), pagesize=(W*mm, H*mm)); c.translate(35*mm, 0)
    c.setFont('Helvetica-Bold', 16); c.drawString(0, 890*mm, 'Dishwasher templates. PRINT AT 100 %. Both check lines must measure 499 to 501 mm.')
    c.setLineWidth(.8); c.line(0, 878*mm, 500*mm, 878*mm); [c.line(x*mm, 875*mm, x*mm, 881*mm) for x in (0, 500)]; c.drawString(505*mm, 876*mm, '500')
    c.line(-18*mm, 300*mm, -18*mm, 800*mm); [c.line(-21*mm, y*mm, -15*mm, y*mm) for y in (300, 800)]; c.saveState(); c.translate(-22*mm, 540*mm); c.rotate(90); c.drawString(0, 0, '500'); c.restoreState()
    c.setFont('Helvetica', 11); c.drawString(0, 862*mm, 'BOARDS. ' + nb); c.saveState(); c.translate(0, 675*mm); ab(0); c.restoreState()
    c.setFont('Helvetica', 11); c.drawString(0, 662*mm, 'BARS C and D. Every slot is three 5/16 in holes, right through.'); c.saveState(); c.translate(0, 605*mm); bar(0, 1); c.restoreState(); c.saveState(); c.translate(0, 552*mm); bar(0, 1); c.restoreState()
    c.setFont('Helvetica', 10); c.drawString(0, 330*mm, 'PIPES. Cut out each strip. ' + np_); c.saveState(); c.translate(0, 30*mm); strips(['B1', 'B2', 'B3', 'F', 'R'], 0); c.restoreState(); c.showPage(); c.save()

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in (end_view, side_view, plan, boards, cutplan, frame, lid, wiring, tables, templates): f()
    print('wrote', sorted(os.listdir(OUT)))
