"""Does everything fit? Overlaps between rack parts, dishes, pipes, feet, hose and pumps. Run: python3 check.py"""
import itertools, math, numpy as np, jets as J
box={n:(a,b,c,d,e,f) for n,a,b,c,d,e,f in J.RAILS+[J.PUMP,J.DRAIN,J.HOSE]+J.FEET}
y1,y2=J.PIPES['y']; r=11.1; z=J.PIPES['z']; e=14.5; x0=J.PIPES['x0']; x1=J.PIPES['x1']
FORK={'pipe 1':(x0,x1,y1-r,y1+r,z-r,z+r),'pipe 2':(x0,x1,y2-r,y2+r,z-r,z+r),'header':(x0-r,x0+r,y1,y2,z-r,z+r),
 'elbow 1':(x0-e,x0+32,y1-e,y1+e,z-e,z+e),'elbow 2':(x0-e,x0+32,y2-e,y2+e,z-e,z+e),'cap 1':(x1-18,x1+4,y1-e,y1+e,z-e,z+e),'cap 2':(x1-18,x1+4,y2-e,y2+e,z-e,z+e)}
box.update(FORK); box['float']=(417,435,91,109,8,60)
bad=[]; fine=[{'bar M','hose'}]                                        # bar M is notched for the hose
def joined(n,m): return (n in FORK and m in FORK) or {n,m} in fine
for (n,a),(m,b) in itertools.combinations(box.items(),2):
    o=[min(a[2*i+1],b[2*i+1])-max(a[2*i],b[2*i]) for i in range(3)]
    if min(o)>.5 and not joined(n,m): bad.append((n,m,[round(q,1) for q in o]))
def lean(P,c,a=math.atan2(12,50)):                                     # cups lean toward the bowls so the bases drain
    q=P-c; return c+np.stack([q[:,0],q[:,1]*math.cos(a)-q[:,2]*math.sin(a),q[:,1]*math.sin(a)+q[:,2]*math.cos(a)],1)+[0,0,8]
S={s.name:s.pts(3) for s in J.plates+J.bowls}; S.update({s.name:lean(s.pts(3),s.c) for s in J.cups})
for s,P in S.items():
    for n,a in list(box.items())+[(q[0],q[1:]) for q in J.cutlery()]:
        k=((P>[a[0],a[2],a[4]])&(P<[a[1],a[3],a[5]])).all(1)
        if k.any(): bad.append((s,n,'%d mm deep'%(P[k][:,2].max()-P[k][:,2].min())))
for s,t in itertools.combinations(S,2):
    P,Q=S[s][::2],S[t][::2]; d=np.sqrt(((P[:,None]-Q[None])**2).sum(-1)).min()
    if d<3.5: bad.append((s,t,'gap %.1f'%d))
# lower the rack straight down, 0 to 8 mm toward the plate end, as a hurried person would
fixed={n:a for n,a in box.items() if n not in {q[0] for q in J.RAILS}}
for dx in range(-8,1):
    for n,x0,x1,y0,y1,z0,z1 in J.RAILS:
        for m,b in fixed.items():
            if {n,m}!={'bar M','hose'} and min(x1+dx,b[1])-max(x0+dx,b[0])>.3 and min(y1,b[3])-max(y0,b[2])>.3 and z0<b[5]-.3: bad.append((n,m,f'hit while lowering, {dx} mm along'))
if __name__=='__main__':
    for b in bad: print('TOUCH',*b)
    print(len(bad),'contacts (dishes resting in their notches are expected)')
    xs=[a for b in box.values() for a in b[:2]]; print('x',min(xs),max(xs),' y',min(b[2] for b in box.values()),max(b[3] for b in box.values()),' top',max(b[5] for b in box.values()))
