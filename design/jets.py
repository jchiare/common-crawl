"""Geometry + jet coverage model. All mm. Origin: inside floor corner of the tub.
x along the tub (plates end -> pump end), y across, z up. Run: python3 jets.py"""
import math, json, sys
import numpy as np

# ---------------- layout (single source for the drawings and tables) ----------------
TUB = dict(L=495, W=346, H=362, OL=581, OW=422, OH=371)
PLATE = dict(R=125, d=20, well=80, n=6, x0=60, p=25, y=213, z=204)      # z: resting in 1/2 in notches. rim plane x0+k*p, faces +x
BOWL  = dict(R=75, d=50, foot=35, n=6, x0=213, p=39, y=82, z=156)       # rim plane, opening faces -x
CUP   = dict(R=45, Rb=34, h=100, nx=3, x0=240, p=92, ys=(213, 306), z=200)  # rim down, mean notch height
CUT   = dict(rows=(25, 75), n=9, x0=46, p=17, z0=100, L=208)
PIPES = dict(y=(51, 262), z=40, od=22.2, x0=18, x1=475)
JET_D = 1.98; V0 = 4.6; G = 9.81
STRIPE_R, FALL_W, TRACK = 22.0, 29.0, 40.0     # film model, see calc.py
T = 12.7
RAILS = [ # name, x0,x1,y0,y1,z0,z1  (one rack; every part is 12.7 mm HDPE)
 ('bar A', 20.7,33.4, 10,336, 67,97), ('bar M', 195,207.7, 10,336, 67,97), ('bar B', 461,473.7, 10,336, 67,97),
 ('plate rail L', 33.4,195, 146.6,159.3, 67,97), ('plate rail R', 33.4,195, 266.6,279.3, 67,97),
 ('bowl rail L', 207.7,461, 30.6,43.3, 67,97),  ('bowl rail R', 207.7,461, 120.6,133.3, 67,97),
 ('cutlery floor 1', 20.7,207.7, 10,40, 97,109.7), ('cutlery floor 2', 20.7,207.7, 60,90, 97,109.7),
 ('cutlery top 1', 20.7,207.7, 10,40, 194,206.7), ('plate comb', 20.7,207.7, 60,95, 194,206.7),
 ('top bar A', 20.7,33.4, 10,97, 164,194), ('top bar M', 195,207.7, 10,97, 164,194), ('post M', 182.3,195, 40,60, 67,194),
 ('leg A1', 8,20.7, 5,35, 0,320), ('leg A2', 8,20.7, 278,308, 0,320),      # legs hug the pipe fork: that fixes y
 ('leg B1', 473.7,486.4, 5,35, 0,320), ('leg B2', 473.7,486.4, 278,308, 0,320),
 ('handle A', 20.7,33.4, 5,329, 290,320), ('handle B', 461,473.7, 5,329, 290,320),
 ('bowl comb', 207.7,461, 151,170, 144,156.7),
 ('cup post M1', 207.7,237.7, 170,182.7, 79,171.3), ('cup post M2', 207.7,237.7, 308,320.7, 79,171.3),
 ('cup post B1', 441,461, 170,182.7, 79,171.3), ('cup post B2', 441,461, 308,320.7, 79,171.3),
 ('cup bar M', 207.7,237.7, 160,346, 171.3,184), ('cup bar B', 431,461, 160,346, 171.3,184),
] + [(f'cup rail {i}', 194,473, y-T/2,y+T/2, 184,202 if i%2 else 214) for i,y in enumerate((188,238,281,331),1)]
SPOON,FORK,KNIFE=22,13.5,10
def cutlery():
    """18 thin plates: row 1 = 6 spoons + 3 knives, row 2 = 6 forks + 3 knives. Heads up."""
    out=[]
    for j,y in enumerate(CUT['rows']):
        for i in range(CUT['n']):
            hw=(KNIFE if i>5 else (SPOON,FORK)[j]); x=CUT['x0']+i*CUT['p']; z=CUT['z0']
            out+= [(f'cut{j+1}{i+1}',x-1,x+1,y-7,y+7,z,z+140),(f'cut{j+1}{i+1}',x-1,x+1,y-hw,y+hw,z+140,z+CUT['L'])]
    return out
PUMP=('wash pump',355,429,151,225,0,111); HOSE=('hose',90,332,171,205,43,73); DRAIN=('drain pump',380,460,277,340,0,50)
# pipe feet: offcuts tied to the sides of the pipes. 'stop' stands taller: bar M rests against it, which fixes x.
FEET=[('stop',208.2,248,273.2,285.9,0,78),
 ('foot 1',75,135,62.1,74.8,0,40),('foot 2',75,135,238.2,250.9,0,40),
 ('float foot',396,456,62.1,74.8,0,60),('float arm',411,441,62.1,107,60,72.7)]
SOLIDS=RAILS+cutlery()+[PUMP,HOSE,DRAIN]+FEET

class Rev:  # surface of revolution about an axis; d(r) is the axial offset
    def __init__(s, name, axis, c, rs, ds): s.name,s.axis,s.c,s.rs,s.ds=name,axis,np.array(c,float),rs,ds
    def f(s,P):
        q=P-s.c; a=s.axis; r=np.sqrt(sum(q[...,i]**2 for i in range(3) if i!=a))
        return q[...,a]-np.interp(r,s.rs,s.ds), r
    def pts(s,step=6):
        out=[]; R=s.rs[-1]; o=[i for i in range(3) if i!=s.axis]
        g=np.arange(-R+step/2,R,step)
        for u in g:
            for v in g:
                r=math.hypot(u,v)
                if r<R:
                    p=np.zeros(3); p[o[0]]=u;p[o[1]]=v;p[s.axis]=np.interp(r,s.rs,s.ds); out.append(p+s.c)
        return np.array(out)

plates=[Rev(f'P{k+1}',0,(PLATE['x0']+k*PLATE['p'],PLATE['y'],PLATE['z']),[0,PLATE['well'],PLATE['R']],[-PLATE['d'],-PLATE['d'],0]) for k in range(6)]
bowls=[Rev(f'B{k+1}',0,(BOWL['x0']+k*BOWL['p'],BOWL['y'],BOWL['z']),[0,BOWL['foot'],BOWL['R']],[BOWL['d'],BOWL['d'],0]) for k in range(6)]

class Cup:  # truncated cone, rim down, leaning 13.5 deg toward -y on its stepped rails so the base drains
    axis=2; ca,sa=math.cos(math.atan2(12,50)),math.sin(math.atan2(12,50))
    def __init__(s,name,x,y): s.name,s.c=name,np.array([x,y,CUP['z']+8],float)
    def local(s,P): q=P-s.c; return np.stack([q[...,0],q[...,1]*s.ca+q[...,2]*s.sa,q[...,2]*s.ca-q[...,1]*s.sa],-1)
    def f(s,P):
        q=s.local(P); r=np.hypot(q[...,0],q[...,1]); z=q[...,2]
        side=r-np.interp(z,[0,CUP['h']],[CUP['R'],CUP['Rb']])
        return np.maximum(side,z-CUP['h']), z       # <0 inside the cavity
    def pts(s,step=6):
        out=[]
        for z in np.arange(3,CUP['h'],step):
            r=np.interp(z,[0,CUP['h']],[CUP['R'],CUP['Rb']])
            for a in np.arange(0,2*math.pi,step/r): out.append((r*math.cos(a),r*math.sin(a),z))
        for u in np.arange(-CUP['Rb'],CUP['Rb'],step):
            for v in np.arange(-CUP['Rb'],CUP['Rb'],step):
                if math.hypot(u,v)<CUP['Rb']: out.append((u,v,CUP['h']))
        q=np.array(out); return s.c+np.stack([q[:,0],q[:,1]*s.ca-q[:,2]*s.sa,q[:,1]*s.sa+q[:,2]*s.ca],1)
cups=[Cup(f'C{j*3+i+1}',CUP['x0']+i*CUP['p'],y) for j,y in enumerate(CUP['ys']) for i in range(3)]

def path(x,pipe,clock,lean,v=V0):
    """clock: degrees from straight up, + toward +y. lean: + toward +x."""
    c,l=math.radians(clock),math.radians(lean)
    d=np.array([math.sin(l),math.cos(l)*math.sin(c),math.cos(l)*math.cos(c)])
    r=PIPES['od']/2; y0=PIPES['y'][pipe]
    p0=np.array([x,y0+r*math.sin(c),PIPES['z']+r*math.cos(c)])
    t=np.arange(0,0.16,0.0002)[:,None]
    P=p0+d*(v*1000)*t; P[:,2]-=0.5*G*1000*t[:,0]**2
    V=np.repeat(d[None]*v*1000,len(t),0); V[:,2]-=G*1000*t[:,0]
    return P,V

def trace(x,pipe,clock,lean):
    P,V=path(x,pipe,clock,lean); best=(10**9,None,None)
    out=np.nonzero((P[:,2]>TUB['H'])|(P[:,1]<-8)|(P[:,1]>TUB['W']+8)|(P[:,0]<-8)|(P[:,0]>TUB['L']+8)|(P[:,2]<20))[0]
    if len(out): best=(out[0],'lid' if P[out[0],2]>TUB['H'] else 'wall',None)
    for n,a,b,c,d,e,f in SOLIDS:
        i=np.nonzero((P[:,0]>a)&(P[:,0]<b)&(P[:,1]>c)&(P[:,1]<d)&(P[:,2]>e)&(P[:,2]<f))[0]
        if len(i) and i[0]<best[0]: best=(i[0],n,'rail')
    for s in plates+bowls:
        g,r=s.f(P); i=np.nonzero((g[1:]*g[:-1]<0)&(r[1:]<s.rs[-1]))[0]
        if len(i) and i[0]<best[0]:
            side='+x' if g[i[0]]>0 else '-x'
            face={'P':{'+x':'front','-x':'back'},'B':{'-x':'inside','+x':'outside'}}[s.name[0]][side]
            best=(i[0],s.name,face)
    for s in cups:
        g,z=s.f(P); i=np.nonzero((g[1:]*g[:-1]<0)&(z[1:]>0))[0]
        # entering through the open rim (z~0) is not a hit
        i=[k for k in i if not (g[k]>0 and abs(z[k])<2 and np.hypot(*s.local(P[k])[:2])<CUP['R'])]
        ins=np.nonzero((g<0)&(z>0))[0]
        if len(i) and i[0]<best[0]: best=(i[0],s.name,'inside' if g[i[0]]<0 else 'outside')
    i,n,f=best
    return n,f,P[min(i,len(P)-1)],V[min(i,len(V)-1)]

def covered(pts,axis,hit,vel):
    """film: a track along the jet direction, then a falling band below it"""
    t=vel.copy(); 
    if axis==0: t[0]=0
    n=np.linalg.norm(t); t=t/n if n else np.array([0,0,1.])
    graze=n/np.linalg.norm(vel)                 # 1 = glancing, 0 = head-on
    L=TRACK*graze; m=np.zeros(len(pts),bool)
    for s in np.arange(0,L+1,8):
        c=hit+t*s; q=pts-c
        if axis==0: near=np.hypot(q[:,1],q[:,2])<STRIPE_R; fall=(np.abs(q[:,1])<FALL_W)&(q[:,2]<0)
        else: near=np.linalg.norm(q,axis=1)<STRIPE_R; fall=(np.hypot(q[:,0],q[:,1])<FALL_W)&(q[:,2]<0)
        m|=near|fall
    return m

# ---------------- hole pattern ----------------
# (what, count, x of first hole, pitch, pipe, clock, lean)
PATTERN=json.load(open(__file__.replace('jets.py','pattern.json')))
def holes(pattern=None):
    H=[]
    for w,n,x,p,pipe,c,l in (pattern or PATTERN):
        for k in range(n): H.append(dict(set=w,x=round(x+k*p,1),pipe=pipe,clock=c,lean=l))
    return H
SURF=[(s,f) for s in plates for f in('front','back')]+[(s,f) for s in bowls for f in('inside','outside')]+[(s,f) for s in cups for f in('inside','outside')]
def coverage(H):
    pts={s.name:s.pts() for s in plates+bowls+cups}; cov={(s.name,f):np.zeros(len(pts[s.name]),bool) for s,f in SURF}; hits=[]
    for h in H:
        n,f,P,V=trace(h['x'],h['pipe'],h['clock'],h['lean']); hits.append((n,f,P.round(0).tolist()))
        if (n,f) in cov:
            s=[q for q in plates+bowls+cups if q.name==n][0]
            cov[n,f]|=covered(pts[n],s.axis,P,V)
    return hits,{k:float(v.mean()) for k,v in cov.items()}

def sloppy(H,builds=60,seed=1):
    """Same pattern, built by hand: rack off by up to 2 mm along x and 1.5 across, each hole off by about 1 mm, 2 deg of lean, 3 deg round the pipe."""
    r=np.random.default_rng(seed); tot={}
    for _ in range(builds):
        dx,dy=r.uniform(-2,2),r.uniform(-1.5,1.5); y=PIPES['y']; PIPES['y']=(y[0]+dy,y[1]+dy)
        _,c=coverage([dict(h,x=h['x']+dx+r.normal(0,.7),clock=h['clock']+r.normal(0,3),lean=h['lean']+r.normal(0,2)) for h in H])
        PIPES['y']=y
        for k,v in c.items(): tot.setdefault(k,[]).append(v)
    return {k:float(np.mean(v)) for k,v in tot.items()}

if __name__=='__main__':
    H=holes(); hits,cov=coverage(H); slop=sloppy(H); print(len(H),'jets')
    for h,q in zip(H,hits): print(h['set'],h['x'],'->',*q)
    for f in ('front','back','inside','outside'):
        for d in 'PBC':
            for n,c in (('exact',cov),('by hand',slop)):
                v=[c for (m,g),c in c.items() if m[0]==d and g==f]
                if v: print(d,f,n,'%.0f%% (worst dish %.0f%%)'%(100*np.mean(v),100*min(v)))
