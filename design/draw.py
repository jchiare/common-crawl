"""All drawings, as SVG, straight from the geometry in jets.py. mm everywhere."""
import math, jets as J
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;')
class D:
    def __init__(s,x0,y0,x1,y1,title,flip=True,minw=760): s.b=(x0,y0,x1,y1); s.o=[]; s.t=title; s.f=flip; s.minw=minw
    def Y(s,y): return s.b[1]+s.b[3]-y if s.f else y
    def box(s,a,b,c,d,cl='pl',r=0):
        y=min(s.Y(c),s.Y(d)); s.o.append(f'<rect x="{a:.1f}" y="{y:.1f}" width="{b-a:.1f}" height="{abs(d-c):.1f}" rx="{r}" class="{cl}"/>')
    def circ(s,x,y,r,cl='pl'): s.o.append(f'<circle cx="{x:.1f}" cy="{s.Y(y):.1f}" r="{r}" class="{cl}"/>')
    def poly(s,p,cl='ln',close=False): s.o.append(f'<path d="M'+'L'.join(f'{x:.1f} {s.Y(y):.1f}' for x,y in p)+('Z' if close else '')+f'" class="{cl}"/>')
    def text(s,x,y,t,cl='',a='middle',rot=0):
        Y=s.Y(y); s.o.append(f'<text x="{x:.1f}" y="{Y:.1f}" class="{cl}" text-anchor="{a}"'+(f' transform="rotate({rot} {x:.1f} {Y:.1f})"' if rot else '')+f'>{esc(t)}</text>')
    def hdim(s,a,b,y,t=None,ext=None):
        s.poly([(a,y),(b,y)],'dm'); 
        for x in(a,b):
            s.poly([(x-2,y-2),(x+2,y+2)],'dm')
            if ext is not None: s.poly([(x,ext),(x,y)],'ex')
        s.text((a+b)/2,y+3,t or f'{b-a:g}','dt')
    def vdim(s,a,b,x,t=None,ext=None):
        s.poly([(x,a),(x,b)],'dm')
        for y in(a,b):
            s.poly([(x-2,y-2),(x+2,y+2)],'dm')
            if ext is not None: s.poly([(ext,y),(x,y)],'ex')
        s.text(x-3,(a+b)/2,t or f'{b-a:g}','dt',rot=-90)
    def note(s,x,y,tx,ty,t,a='start'): s.poly([(x,y),(tx,ty)],'ld'); s.circ(x,y,1.6,'dot'); s.text(tx+(3 if a=='start' else -3),ty-3,t,'nt',a)
    def svg(s):
        x0,y0,x1,y1=s.b
        return f'<div class="scroll"><svg class="dw" viewBox="{x0} {y0} {x1-x0} {y1-y0}" style="min-width:{s.minw}px" role="img" aria-label="{esc(s.t)}">'+''.join(s.o)+'</svg></div>'
R={n:(a,b,c,d,e,f) for n,a,b,c,d,e,f in J.RAILS}
P,B,C,PI=J.PLATE,J.BOWL,J.CUP,J.PIPES
def wall(d,plan):   # tub taper is an estimate above the floor
    d.poly([(-22,371),(-20,362),(0,0),(495,0),(515,362),(517,371)] if plan=='x' else [(-22,371),(-20,362),(0,0),(346,0),(366,362),(368,371)],'tub')
def side():
    d=D(-95,-62,665,440,'Side view of the tub, rack, pump and lid, with sizes in millimetres'); wall(d,'x')
    d.poly([(3,31),(2,2),(493,2),(497,57)],'wat',True)
    d.box(-32,527,362,369,'lid')
    for x,n in((115,'fan in'),(350,'fan out')):
        d.box(x-60,x+60,369,394,'part'); d.text(x,378,n,'nt'); d.box(x-80,x+80,341,343,'rk')
        for q in(-52,52): d.box(x+q-3,x+q+3,343,362,'th')
    for n in('leg A1','leg B1','bar A','bar M','bar B','bowl rail L','plate rail L','cup rail 4','cup bar M','cup bar B','cup post M1','cup post B1','handle A','handle B','plate comb','bowl comb','cutlery floor 2','top bar A','top bar M'):
        a=R[n]; d.box(a[0],a[1],a[4],a[5],'rk')
    for s in J.plates:
        x=s.c[0]; d.poly([(x,79),(x-20,124),(x-20,284),(x,329)],'gl')
    for s in J.bowls:
        x=s.c[0]; d.poly([(x,81),(x+50,121),(x+50,191),(x,231)],'gl')
    for i in range(3):
        x=C['x0']+i*C['p']; d.poly([(x-45,200),(x-34,300),(x+34,300),(x+45,200)],'gl')
    d.box(18,479,29,51,'pipe'); f=J.FEET[0]; d.box(f[1],f[2],f[5],f[6],'rk'); a=J.PUMP; d.box(a[1],a[2],0,111,'part',4); d.text((a[1]+a[2])/2,16,'pump','nt'); d.box(90,332,43,73,'hs')
    d.hdim(0,495,-22,'495 tub floor',0); d.hdim(8,486.4,-42,'478 rack',0)
    d.hdim(60,185,404,'plates: 6 at 25'); d.hdim(213,408,418,'bowls: 6 at 39')
    d.vdim(0,362,-48,'362 inside',-20); d.vdim(79,329,-68,'250 plate',40); d.vdim(0,394,-86,'394 total',-30)
    d.note(300,40,560,130,'jet pipe,'); d.text(563,115,'centre 40 up','nt','start')
    d.note(330,205,560,215,'cup rails'); d.note(400,350,560,310,'splash plate,'); d.text(563,295,'20 under lid','nt','start')
    d.note(480,300,560,260,'leg'); d.note(228,60,560,88,'stop: bar M rests on it'); d.note(490,50,560,55,'water, 57 deep'); d.text(563,40,'here, 32 at far end','nt','start')
    return d.svg()
def end():
    d=D(-80,-50,560,440,'End view through the plates and cutlery',minw=640); wall(d,'y'); d.box(-30,376,362,369,'lid')
    d.poly([(3,42),(1,2),(345,2),(348,42)],'wat',True)
    d.circ(P['y'],P['z'],125,'gl'); d.circ(P['y'],P['z'],80,'gl')
    for n in('leg A1','leg A2','bar A','handle A','plate rail L','plate rail R','cutlery floor 1','cutlery floor 2','cutlery top 1','plate comb'): a=R[n]; d.box(a[2],a[3],a[4],a[5],'rk')
    for y,h in zip(J.CUT['rows'],(22,13.5)): d.box(y-7,y+7,110,240,'th'); d.box(y-h,y+h,240,308,'th',9)
    for y in PI['y']: d.circ(y,40,11.1,'pipe')
    d.vdim(0,79,-30,'79',30); d.vdim(67,97,-52,'67-97',10); d.vdim(194,206.7,-52,'194',10)
    d.hdim(0,51,-14,'51',0); d.hdim(51,262,-14,'211',0); d.hdim(0,346,-34,'346 tub floor',0)
    d.note(262,40,400,40,'jet pipe 2'); d.note(273,82,400,90,'plate rails: 153 and 273'); d.note(92,200,400,200,'plate comb: stops tipping'); d.note(25,280,400,290,'spoons + 3 knives'); d.note(75,260,400,250,'forks + 3 knives'); d.note(213,329,400,335,'plate, 33 below the lid')
    return d.svg()
def floor():
    d=D(-70,-62,640,400,'Plan of the tub floor: jet pipes, pumps, hose and rack feet',flip=True); d.box(0,495,0,346,'tub',24)
    for y in PI['y']: d.box(18,475,y-11,y+11,'pipe'); d.box(457,479,y-14.5,y+14.5,'pipe',2)
    d.box(7,29,51,262,'pipe')
    for y in PI['y']: d.box(3.5,48,y-14.5,y+14.5,'pipe',3)
    d.box(3.5,50,173.5,202.5,'pipe',3); d.box(50,90,170,206,'pipe',3); d.box(90,332,171,205,'hs')
    a=J.PUMP; d.circ((a[1]+a[2])/2,188,37,'part'); d.circ((a[1]+a[2])/2,188,50,'ld'); d.text((a[1]+a[2])/2,185,'wash pump','nt')
    a=J.DRAIN; d.box(a[1],a[2],a[3],a[4],'part',4); d.text((a[1]+a[2])/2,305,'drain pump','nt')
    d.circ(426,100,9,'part')
    for n,x0,x1,y0,y1,z0,z1 in J.FEET: d.box(x0,x1,y0,y1,'rk')
    for n in('leg A1','leg A2','leg B1','leg B2'): a=R[n]; d.box(a[0],a[1],a[2],a[3],'rk')
    d.hdim(0,18,362,'18',300); d.hdim(18,479,362,'461 to cap end'); d.hdim(0,392,-24,'392 pump centre',0); d.hdim(0,495,-46,'495',0)
    d.vdim(0,51,-14,'51',18); d.vdim(51,262,-14,'211',18); d.vdim(0,188,-34,'188 tee',18); d.vdim(0,346,-54,'346',0)
    d.note(426,100,530,125,'float switch on its foot'); d.note(442,68,530,92,'float foot'); d.note(470,51,530,60,'cap: do not glue'); d.note(480,20,530,28,'rack leg: hugs the pipe'); d.note(430,215,530,215,'mesh filter, 100 dia.'); d.note(230,280,530,320,'stop, 78 tall'); d.note(105,68,530,-6,'plain foot, 40 tall (2)'); d.note(270,188,530,160,'1-1/8 in hose')
    d.text(60,100,'plate end: raise the tub 25','nt','start'); d.text(300,232,'low end','nt')
    return d.svg()
def plan():
    d=D(-50,-40,620,400,'Plan of the rack with dishes in place'); d.box(0,495,0,346,'tub',24)
    for n,a in R.items():
        if 'leg' in n or n in('cutlery floor 1','cutlery floor 2'): continue
        d.box(*a[:4],'rk')
    for s in J.plates: d.box(s.c[0]-20,s.c[0],88,338,'gl',3)
    for s in J.bowls: d.poly([(s.c[0],7),(s.c[0]+50,47),(s.c[0]+50,117),(s.c[0],157)],'gl')
    for s in J.cups: d.circ(s.c[0],s.c[1],45,'gl')
    for n,x0,x1,y0,y1,z0,z1 in J.cutlery():
        if z1>250: d.box(x0,x1,y0,y1,'th')
    d.hdim(20.7,473.7,360,'453 over the bars'); d.vdim(10,336,-20,'326 bars',20)
    for y,t in((25,'spoon row 25'),(75,'fork row 75')): d.note(190,y,520,y-10,t)
    d.note(300,82,520,100,'bowls, centre 82'); d.note(424,213,520,200,'cups 213'); d.note(424,306,520,300,'cups 306'); d.note(60,330,520,335,'plates, centre 213')
    return d.svg()
def holesdraw():
    H=J.holes(); out=[]
    for p in(0,1):
        d=D(0,-34,500,40,f'Pipe {p+1} unrolled, with hole positions',minw=900)
        d.box(32,468,-13,13,'pipe'); d.poly([(32,0),(468,0)],'dm'); d.text(2,-3,f'pipe {p+1}','nt','start'); 
        for x in range(50,470,50): d.poly([(x,-15),(x,-13)],'dm'); d.text(x,-24,x,'dt')
        for h in H:
            if h['pipe']==p and h['clock']!=180: d.circ(h['x'],h['clock']*math.pi*22.2/360,1.6,{0:'h0',10:'h1',20:'h2'}[abs(h['lean'])]+(' neg' if h['lean']<0 else ''))
        d.text(250,24,'far side (y larger)  /  paper strip wrapped round the pipe, centre line = top','dt'); out.append(d.svg())
    return ''.join(out)
def rows():
    out=[]
    for p in(0,1):
        for h in sorted((h for h in J.holes() if h['pipe']==p),key=lambda h:(h['clock'],h['lean'],h['x'])):
            out.append((p+1,h['x'],h['clock'],round(h['clock']*math.pi*22.2/360,1),h['lean'],h['set']))
    return out
# ---- rack parts: name, how many per rack, length, width, holes ----
def f(v): return f'{v:.0f}'
def cut():
    pl=[J.PLATE['x0']+k*25-33.4 for k in range(6)]; pc=[x+12.7 for x in pl]; bl=[213+39*k-207.7 for k in range(6)]
    dx=math.sqrt(45**2-25**2); cu=sorted(240+92*i+s*dx-194 for i in range(3) for s in(-1,1)); cl=[46+17*i-20.7 for i in range(9)]
    return [('Plate rails',1,162,62,'pair',pl,'1/2 in holes on the centre line, then saw along it: 2 rails, 30 tall'),
     ('Bowl rails',1,253,62,'pair',bl,'same'),
     ('Cup rails',2,279,50,'cup',cu,'1/2 in holes 30 from one edge, saw along the line: one rail 30 tall, one 18 tall'),
     ('Plate comb + fork slots',1,187,43,'comb',pc,'1/2 in holes 35 from one edge, saw along the line, keep the 35 side. Fork slots: 2 touching 3/8 in holes each, centred 14 from that edge, then file out the points between them until a handle drops through, about 5 wide'),
     ('Bowl comb',1,253,27,'comb19',bl,'1/2 in holes 19 from one edge, saw along the line'),
     ('Spoon strip',1,187,30,'slots',cl,'9 slots, 2 touching 3/8 in holes each, side by side across the strip. File out the points as above'),
     ('Cutlery floors',2,187,30,'',[25+17*i for i in range(9)],'9 dimples, 3/8 in and 4 deep, at the same distances as the spoon strip slots, 1/8 in drain hole in each'),
     ('Bars A, M, B',3,326,30,'',[],'M only: notch 45 long x 12 deep in the lower edge, 155 to 200 from its cutlery end (y 10), for the hose'),
     ('Legs',4,320,30,'',[],'round the feet'),('Handles',2,324,30,'',[],'round every edge'),
     ('Top bars',2,87,30,'',[],''),('Post M',1,127,20,'',[],''),('Cup posts M',2,92,30,'',[],''),('Cup posts B',2,92,20,'',[],''),('Cup bars',2,186,30,'',[],'')]
def strips():
    d=D(0,0,640,330,'Hole positions along the notched strips',flip=False); y=22
    for n,q,L,W,k,xs,_ in cut():
        if not k: continue
        yy={'pair':W/2,'cup':30,'comb':35,'comb19':19,'slots':0}[k]*.62; h=W*.62
        d.o.append(f'<rect x="150" y="{y}" width="{L*1.6:.0f}" height="{h:.0f}" class="rk"/>'+('' if k=='slots' else f'<path d="M144 {y+yy:.1f}H{156+L*1.6:.0f}" class="sw"/>'))
        if k in('comb','slots'):                       # cutlery slots, drawn to the same scale
            c=(14 if k=='comb' else 15)*.62; sx=[J.CUT['x0']+17*i-20.7 for i in range(9)]
            for x in sx: d.o.append(f'<rect x="{150+x*1.6-5:.1f}" y="{y+c-5.9:.1f}" width="10" height="11.8" rx="4" class="th"/>'+(f'<text x="{150+x*1.6:.1f}" y="{y-4 if k=="comb" else y+h+11:.1f}" class="dt" text-anchor="middle">{x:.0f}</text>'))
            if k=='slots': xs=[]
        for x in xs: d.o.append(f'<circle cx="{150+x*1.6:.1f}" cy="{y+yy:.1f}" r="5" class="th"/><text x="{150+x*1.6:.1f}" y="{y+h+11:.1f}" class="dt" text-anchor="middle">{x:.0f}</text>')
        d.o.append(f'<text x="4" y="{y+h/2:.1f}" class="nt">{n}</text><text x="4" y="{y+h/2+13:.1f}" class="dt">{L} x {W}</text>'); y+=h+(38 if k=='comb19' else 34)
    d.b=(0,0,640,y); return d.svg()
def board():
    """shelf packing of one rack on one 610 x 457 board, 2 mm saw cut"""
    it=[]
    for n,q,L,W,*_ in cut(): it+=[(W,L,n)]*q
    it.sort(reverse=True); sh=[]
    for w,l,n in it:
        for s in sh:
            if w<=s[1] and s[2]+l<=610: s[3].append((s[2],l,w,n)); s[2]+=l+2; break
        else: y=sh[-1][0]+sh[-1][1]+2 if sh else 0; sh.append([y,w,l+2,[(0,l,w,n)]])
    top=sh[-1][0]+sh[-1][1]; assert top<=457,top
    d=D(-4,-4,614,461,'How one rack fits on one cutting board',flip=False,minw=640); d.o.append('<rect width="610" height="457" class="tub"/>')
    for y,h,_,ps in sh:
        for x,l,w,n in ps: d.o.append(f'<rect x="{x}" y="{y}" width="{l}" height="{w}" class="rk"/><text x="{x+l/2}" y="{y+w/2+4}" class="dt" text-anchor="middle">{n if l>150 else n.split()[0]} {l}</text>')
    d.o.append(f'<text x="305" y="{(top+457)/2+4:.0f}" class="nt" text-anchor="middle">spare: pipe feet and tub shims (the second board has the same strip)</text>'); return d.svg()
def lid():
    d=D(-70,-64,690,400,'Lid from above, with fan holes and splash plates'); d.box(-32,527,-28,374,'lid',18); d.box(-20,515,-20,366,'ex',16)
    for x,y,n in((115,213,'air in'),(350,205,'air out')):
        d.box(x-80,x+80,y-80,y+80,'ex'); d.box(x-60,x+60,y-60,y+60,'part',6); d.circ(x,y,55,'pipe'); d.text(x,y-3,n,'nt')
        for a in(-52.5,52.5):
            for b in(-52.5,52.5): d.circ(x+a,y+b,2.2,'dot')
    d.hdim(0,115,-48,'115',213); d.hdim(115,350,-48,'235',205); d.vdim(0,213,-48,'213',115); 
    d.note(115,268,540,300,'hole 110 dia.'); d.note(402,257,540,260,'4 bolts, 105 apart'); d.note(430,150,540,150,'splash plate 160 x 160,'); d.text(543,135,'20 under the lid','nt','start'); d.note(515,60,540,60,'magnet at this end'); d.text(543,30,'measure from the','nt','start'); d.text(543,17,'tub floor edges','nt','start'); d.text(-12,300,'cable-tie hinge along this end','nt',rot=-90)
    return d.svg()
def place():
    """where every rack part goes, from the same list as the fit check"""
    to={'bar A':'the frame','bar M':'the frame','bar B':'the frame','plate rail':'ends, through bars A and M','bowl rail':'ends, through bars M and B','cutlery floor':'down into bars A and M','cutlery top':'down into top bars A and M','plate comb':'down into top bars A and M','top bar A':'leg A1 *','top bar M':'post M *','post M':'bar M *','leg A':'bar A *','leg B':'bar B *','handle A':'legs A *','handle B':'legs B *','bowl comb':'its edge, through cup posts M1 and B1','cup post M':'its edge, through bar M','cup post B':'its edge, through bar B','cup bar':'down into its two cup posts','cup rail':'up, through the cup bars'}
    f=lambda v:f'{v:g}'; nm=lambda n:{'cutlery top 1':'Spoon strip'}.get(n,n[0].upper()+n[1:])
    return [(nm(n),f'{f(a)} to {f(b)}',f'{f(c)} to {f(d)}',f'{f(e)} to {f(g)}',next(v for k,v in to.items() if n.startswith(k))) for n,a,b,c,d,e,g in J.RAILS]
def feet():
    f=lambda v:f'{v:g}'; return [(n[0].upper()+n[1:],f'{b-a:.0f} x '+(f'{g-e:.0f}' if 'arm' not in n else f'{d-c:.0f}'),f'{f(a)} to {f(b)}',f'{f(c)} to {f(d)}',f'{f(e)} to {f(g)}') for n,a,b,c,d,e,g in J.FEET]
def wiring():
    d=D(0,0,900,520,'Wiring diagram',flip=False,minw=860); o=d.o
    def b(x,y,w,h,t,*s): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="part"/><text x="{x+w/2}" y="{y+18}" class="nt" text-anchor="middle">{esc(t)}</text>'+''.join(f'<text x="{x+w/2}" y="{y+34+i*14}" class="dt" text-anchor="middle">{esc(q)}</text>' for i,q in enumerate(s)))
    def w(p,cl): o.append(f'<path d="{p}" class="{cl}"/>')
    def t(x,y,s,a='start'): o.append(f'<text x="{x}" y="{y}" class="dt" text-anchor="{a}">{esc(s)}</text>')
    w('M130 60H190','wr'); w('M270 60H345','wr'); w('M310 60V130H345','wr'); w('M500 60H880','wr'); w('M620 60V85','wr'); w('M620 123V150','ws'); w('M455 130H475V95','wr')
    w('M130 90H160V490H880','wk')
    b(10,40,120,64,'12 V 5 A supply','+ (screw jack)','− (screw jack)'); b(190,42,80,40,'5 A fuse'); b(345,40,155,55,'Car relay contact','30 in, 87 out, 87a unused'); b(345,112,110,40,'Lid reed'); t(462,146,'reed to 86, 85 to −'); t(520,52,'+12 V, only while the lid is shut')
    b(530,150,180,230,'Arduino Nano + shield'); b(560,85,120,38,'12 V to 5 V USB'); 
    for i,q in enumerate(['USB socket: 5 V in','VIN: leave empty','5V: to relay board VCC','D4: to IN1, wash','D5: to IN2, drain','D6: to IN3, rinse','D7: to IN4, fans','D8: to buzzer +','D2: from button','D3: from float']): t(545,190+i*19,q)
    b(190,190,150,60,'Button','other leg to −'); b(190,270,150,60,'Float switch','other leg to −'); b(190,350,150,50,'Buzzer +','− leg to −')
    w('M340 220H440V342H530','ws'); w('M340 300H420V361H530','ws'); w('M340 372H460V323H530','ws')
    b(745,150,140,230,'4-relay board')
    for i,q in enumerate(['wash pump','drain pump','rinse pump','both fans']): t(757,192+i*48,f'{i+1}: COM from +12 V'); t(757,207+i*48,f'    NO to {q} +')
    w('M710 247H745','ws'); w('M710 266H745','ws'); w('M710 285H745','ws'); w('M710 304H745','ws'); w('M880 60V150','wr'); w('M620 380V490','wk'); w('M815 380V490','wk')
    b(400,425,190,48,'Pumps and fans','− wires to −; diode across each'); w('M495 473V490','wk'); t(180,508,'Black: terminal ways 1 to 7, linked together. Red after the lid relay: ways 8 to 12, linked together. Diode stripe faces +.')
    return d.svg()
