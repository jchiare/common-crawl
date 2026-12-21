"""Does everything fit? Overlaps between rack parts, dishes, pipes and pumps. Run: python3 check.py"""
import itertools, math, numpy as np, jets as J
box={n:(a,b,c,d,e,f) for n,a,b,c,d,e,f in J.RAILS+[J.PUMP,J.DRAIN]}
y1,y2=J.PIPES['y']; r=11.1; z=J.PIPES['z']; e=14.5; x0=J.PIPES['x0']
box.update({'rail 1':(x0,J.PIPES['x1']+4,y1-r,y1+r,z-r,z+r),'rail 2':(x0,J.PIPES['x1']+4,y2-r,y2+r,z-r,z+r),
 'header':(x0-r,x0+r,y1,y2,z-r,z+r),'elbow 1':(x0-e,x0+32,y1-e,y1+e,z-e,z+e),'elbow 2':(x0-e,x0+32,y2-e,y2+e,z-e,z+e)})
bad=[]
for (n,a),(m,b) in itertools.combinations(box.items(),2):
    o=[min(a[2*i+1],b[2*i+1])-max(a[2*i],b[2*i]) for i in range(3)]
    if min(o)>.5 and not({n,m}<={'header','elbow 1','elbow 2','rail 1','rail 2'}): bad.append((n,m,[round(q,1) for q in o]))
S=J.plates+J.bowls+J.cups
for s in S:
    P=s.pts(3)
    for n,a in list(box.items())+[(q[0],q[1:]) for q in J.cutlery()]:
        k=((P>[a[0],a[2],a[4]])&(P<[a[1],a[3],a[5]])).all(1)
        if k.any(): bad.append((s.name,n,'%d mm deep'%(P[k][:,2].max()-P[k][:,2].min())))
for s,t in itertools.combinations(S,2):
    P=s.pts(5);Q=t.pts(5); d=np.sqrt(((P[:,None]-Q[None])**2).sum(-1)).min()
    if d<3.5: bad.append((s.name,t.name,'gap %.1f'%d))
for b in bad: print('TOUCH',*b)
print(len(bad),'contacts (dishes resting in their notches are expected)')
xs=[a for b in box.values() for a in b[:2]]; print('x',min(xs),max(xs),' y',min(b[2] for b in box.values()),max(b[3] for b in box.values()),' top',max(b[5] for b in box.values()))
