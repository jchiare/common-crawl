"""Every number in the design doc comes from here. Run: python3 calc.py"""
import json, math, os
import jets as J
g=9.81; rho=990.; mu=6.2e-4; gamma=0.045          # water ~43 C; gamma with detergent (assumed)
def p(*a): print(*a)

# --- load (IKEA package masses; cutlery estimated) ---
m_glass=6*(.36+.23+.28); m_steel=18*.035
C_dish=m_glass*.84+m_steel*.50                    # kJ/K
A=6*(2*math.pi*.125**2*1.05+2*(math.pi*.075**2+math.pi*.075*.05)+(2*math.pi*.0385*.1*2+2*math.pi*.032**2))+18*.006
m_rack=sum((b-a)*(d-c)*(f-e) for _,a,b,c,d,e,f in J.RAILS)*.95e-6; C_rack=m_rack*1.9        # HDPE, warms right through in 4 min
def load(): p(f'RACK  {m_rack:.2f} kg of HDPE, C={C_rack:.2f} kJ/K'); p(f'LOAD  {m_glass+m_steel:.2f} kg, C={C_dish:.2f} kJ/K (= {C_dish/4.18:.2f} L of water), wet area {A:.2f} m2')

# --- water ---
JUG=3.8; WASH=2*JUG; RINSE=JUG; HEEL=.35                 # HEEL is ASSUMED: what the drain pump cannot reach
FLOOR=.495*.346; TILT=25.4                        # mm lift at the plate end
def depth(V): return V/FLOOR+TILT/2               # depth at the pump-end wall, mm (whole floor covered)
AT_PUMP=(495-392)*TILT/495                        # the wash pump stands this much higher
IN_AIR=.6+.35                                     # L in flight/on dishes + in pipes while pumping
def water():
    p(f'WATER wash {WASH:.1f} + rinse {RINSE:.1f} = {WASH+RINSE:.1f} L')
    for n,V in(('wash still',WASH),('wash running',WASH-IN_AIR),('rinse still',RINSE+HEEL),('rinse running',RINSE+HEEL-IN_AIR),('float drops (28 mm)',(28-TILT/2)*FLOOR)):
        p(f'      {n:20s} {V:4.1f} L  end wall {depth(V):.0f} mm, at the wash pump {depth(V)-AT_PUMP:.0f} mm')
    for h in(.35,.7,1.3): p(f'      if {h} L cannot be drained: {h/(RINSE+h)*100:.0f}% of the detergent strength is left in the rinse')

# --- heat ---
C_tub=1.7*1.9*.6+C_rack                           # 60% of the PP tub warms in time, plus the rack
Cw=4.15
def mix(V,Tw,C,T): return (V*Cw*Tw+C*T)/(V*Cw+C)
UA=6*.9/1000                                      # kW/K, tub in still air, outside film
def heat(T_tap=49,T_room=21,V=WASH):
    Tj=T_tap-1.5                                  # loss while filling and pouring (assumed)
    T0=mix(V,Tj,C_dish+C_tub,T_room)
    loss=UA*(T0-T_room)+.10                       # +100 W steam past the lid (assumed)
    T1=T0-loss*240/(V*Cw+C_dish+C_tub)
    Tr=mix(RINSE,Tj-1,C_dish+C_tub+HEEL*Cw,T1-1)
    return T0,T1,Tr
def heat_report():
    for V in(JUG,WASH):
        a=heat(V=V); p(f'HEAT  {V:.1f} L wash at 49 C tap: start {a[0]:.1f}, end {a[1]:.1f}, rinse {a[2]:.1f} C')
    for T in(45,52,54): a=heat(T_tap=T); p(f'      {T} C tap: start {a[0]:.1f}, end {a[1]:.1f}, rinse {a[2]:.1f} C')
    p(f'      60 W 12 V heater for 5 min adds {60*300/1000/(WASH*Cw+C_dish+C_tub):.1f} C')

# --- pump and jets ---
CURVE=[(0,63.1),(.61,57.5),(1.67,45.4),(2.56,15.1),(2.74,0)]   # Pentair sheet at 13.6 V: m, L/min (0.61 interpolated)
def pump(H,V=12.):
    r=V/13.6; H=H/r**2
    if H>=2.74: return 0.
    for (h0,q0),(h1,q1) in zip(CURVE,CURVE[1:]):
        if H<=h1: return r*(q0+(q1-q0)*(H-h0)/(h1-h0))
N=len(J.holes()); D=1.98e-3; CD=.70
def loss(Q):                                      # m, Q L/min: hose + reducer + tee, header, rail
    q=Q/60000; v1=q/(math.pi*.0234**2/4); v2=q*.5/(math.pi*.0182**2/4)
    return .03*.35/.0286*(q/(math.pi*.0286**2/4))**2/2/g + 1.5*v1**2/2/g + 1.8*v2**2/2/g + .025*.45/.0182*v2**2/2/g/3
def operate(n=N,V=12.,d=D):
    lo,hi=.01,2.7
    for _ in range(60):
        H=(lo+hi)/2; Q=n*CD*math.pi*d*d/4*math.sqrt(2*g*H)*60000
        if pump(H+loss(Q)+.02,V)>Q: lo=H
        else: hi=H
    return Q,H,loss(Q)
def stripe(q):                                    # q L/min per jet; Wilson et al. 2012 / Aouad 2016 eq. 4, beta=90
    m=q/60000*rho; return .276*(m**3/(mu*rho*gamma))**.25*1000
def jets():
    for V in(12.,11.4):
        Q,H,l=operate(V=V); q=Q/N; v=math.sqrt(2*g*H)
        p(f'JETS  {V} V: {Q:.1f} L/min at the nozzles, {q:.2f} L/min each, head {H:.2f} m ({H*g*rho/1e5:.2f} bar), {v:.1f} m/s, pipe loss {l:.2f} m')
        p(f'      film half-width R={stripe(q):.0f} mm, wet band on plastic 2x4/3R={2*4/3*stripe(q):.0f} mm; jet hits plate at {rho*v*v/2/1000:.1f} kPa')
    p(f'      whole wash passes the jets {operate()[0]*4/WASH:.0f} times in 4 min')
    for r in ('',):
        for d,n in((1.59e-3,N),(1.98e-3,40)): 
            Q,H,l=operate(n,12,d); p(f'      alt {n} x {d*1000:.2f} mm: {Q:.0f} L/min, {math.sqrt(2*g*H):.1f} m/s, R={stripe(Q/n):.0f} mm')

# --- drain ---
def small(H): return 13.3*(1-H/5)*.75             # 800 L/h, 5 m pump; straight line, x0.75 for hose (assumed)
def drain():
    q=small(.45); Vf=(28-TILT/2)*FLOOR
    p(f'DRAIN {q:.1f} L/min: wash water {(WASH-.1)/q*60:.0f} s, rinse {(RINSE+.2)/q*60:.0f} s, fill {RINSE/small(.3)*60:.0f} s; {Vf:.1f} L left when the float drops = {Vf/q*60:.0f} s')
    for f in(.5,): p(f'      if the pump is half as good: {(WASH-.1)/q/f*60:.0f} s, {RINSE/small(.3)/f*60:.0f} s')

# --- drying ---
def pws(T): return 610.94*math.exp(17.625*T/(T+243.04))
def w(T,rh=1.): e=rh*pws(T); return .622*e/(101325-e)
def dry(film=20.,pool=20.,T0=44.,room=21.,rh=.5,cfm=65.,h=8.,tmax=7200,fan=True):
    """film: thin water, wet area shrinks with it. pool: beads and puddles, on 3% of the area. g."""
    T=T0; Wf,Wp=film,pool; f0=max(film,1e-6); p0=max(pool,1e-6); hm=h/1007/.9   # kg/m2s (Lewis)
    ma=cfm*4.72e-4*1.19; t=0; wa=w(room,rh); trace=[]
    while Wf+Wp>.5 and t<tmax:
        Af=A*(Wf/f0)**.67; Ap=.03*A*(Wp/p0)**.67 if Wp>0 else 0
        Ae=Af*1.0+Ap*2.0                          # beads stand proud: edge evaporation counts double (assumed)
        k=hm*Ae; we=(ma*wa+k*w(T))/(ma+k)         # well-mixed air in the tub
        e=k*(w(T)-we)                             # kg/s
        Ta=room+(T-room)*(h*A/1007)/(ma+h*A/1007)
        T+=(-e*2400-h*A*(T-Ta)/1000)/(C_dish+(Wf+Wp)*.00418)
        s=Af/Ae if Ae else 0
        Wf=max(0,Wf-e*1000*s); Wp=max(0,Wp-e*1000*(1-s)); t+=1
        trace.append((t,T,Wf+Wp))
    return t,T,Wf+Wp,trace
def drying():
    z,tt=.2,60; h=math.sqrt(mu*z/(rho*g*tt))
    p(f'DRY   film after {tt} s of draining: {h*1e6:.0f} um at the bottom of a plate, mean {h*2/3*1e6:.0f} um -> {A*h*2/3*1e6:.0f} g on {A:.2f} m2')
    p('      air-side h = 8 W/m2K is ASSUMED: theory for this air speed gives about 4, fans stirring the tub more')
    p(f'      heat to evaporate 40 g: {40*2.4:.0f} kJ; dishes give {C_dish*(44-24):.0f} kJ cooling 44 -> 24 C')
    for f,b in((10,5),(12,10),(15,15),(20,20),(20,40)):
        t,T,left,tr=dry(f,b); at=[x for x in tr if x[0]==min(425,len(tr))][0]
        p(f'      {f:2d} g film + {b:2d} g beads: dry in {t/60:4.1f} min (dishes end {T:.0f} C); at 7 min {at[2]:.1f} g left')
    for k in(dict(cfm=30),dict(h=4),dict(h=13),dict(h=25),dict(rh=.7),dict(T0=38)): t,_,_,tr=dry(12,10,**k); p('      12+10 g with',k,f'{t/60:.0f} min, {tr[min(425,len(tr))-1][2]:.1f} g left at 7 min')
if __name__=='__main__':
    load(); water(); heat_report(); jets(); drain(); drying()
