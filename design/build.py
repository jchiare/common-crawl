"""Builds ../index.html from template.html, the drawings, the parts list, the firmware and the simulator."""
import base64, contextlib, io, json, os, sys
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here); sys.dont_write_bytecode=True
import jets as J, draw as W, calc
from draw import esc
rd=lambda *p: open(os.path.join(here,*p),encoding='utf8').read()
parts=json.loads(rd('parts.json')); total=sum(p[2]*p[3] for p in parts)
how={'page':'seen on the page','search':'search result','guess':'my guess'}
def table(head,rows,cls='stack'): return f'<table class="{cls}"><thead><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
rows=[]; 
for g in dict.fromkeys(p[0] for p in parts):
    rows+=[[(f'<a href="{esc(u)}">{esc(n)}</a>' if u else esc(n))+(f'<small>{esc(d)}</small>' if d else ''),q,f'${q*c:.2f}',how[k]] for a,n,q,c,k,u,d in parts if a==g]
    rows.append([f'<b>{g} subtotal</b>','',f'<b>${sum(p[2]*p[3] for p in parts if p[0]==g):.2f}</b>',''])
hits,cov=J.coverage(J.holes()); slop=J.sloppy(J.holes()); name={'P':'Plate','B':'Bowl','C':'Cup'}; use={('P','front'):'eating side',('P','back'):'underside',('B','inside'):'inside',('B','outside'):'outside',('C','inside'):'inside',('C','outside'):'outside'}
cv=[]
bar=lambda x: f'<i class="bar" style="--v:{100*x:.0f}%"></i>{100*x:.0f}%'
for (t,f),u in use.items():
    v=[c for (n,g),c in cov.items() if n[0]==t and g==f]; k=sum(1 for n,g,_ in hits if n[0]==t and g==f)/6
    cv.append([f'{name[t]}, {u}',f'{k:.1f}'.rstrip('0').rstrip('.') if k else '0',f'{100*sum(v)/6:.0f}%',bar(sum(c for (n,g),c in slop.items() if n[0]==t and g==f)/6)])
cv.append(['Cutlery','0','0%',bar(0)])
js=[]
for h,(n,f,p) in zip(J.holes(),hits):
    P,_=J.path(h['x'],h['pipe'],h['clock'],h['lean']); d=((P-p)**2).sum(1).argmin(); idx=[int(d*i/5) for i in range(6)]
    js.append([[round(P[i,0]),round(P[i,2])] for i in idx])
buf=io.StringIO()
with contextlib.redirect_stdout(buf): calc.load(); calc.water(); calc.heat_report(); calc.jets(); calc.drain(); calc.drying()
Q,H,_=calc.operate()
v={'css':rd('draw.css'),'total':f'{total:.0f}','parts':table(['Part','Qty','Cost','Price source'],rows),'coverage':table(['Surface','Jets each','Drilled perfectly','Built by hand'],cv,''),
 'holes':table(['Pipe','x','Angle','Round pipe','Lean','For'],[(a,b,f'{c}°',d,f'{e}°',g) for a,b,c,d,e,g in W.rows()],'num'),
 'cut':table(['Part','Per rack','Size, 12.7 thick','Do this'],[(a,b,f'{c} x {d}',h) for a,b,c,d,_,_,h in W.cut()]),
 'place':table(['Part','x','y','z','Screwed to'],W.place()),'feet':table(['Part','Size, 12.7 thick','x','y','z'],W.feet()),
 'side':W.side(),'end':W.end(),'floor':W.floor(),'plan':W.plan(),'pipes':W.holesdraw(),'strips':W.strips(),'board':W.board(),'lid':W.lid(),'wiring':W.wiring(),
 'calc':esc(buf.getvalue()),'cycle':esc(rd('..','firmware','dishwasher','cycle.h')),'ino':esc(rd('..','firmware','dishwasher','dishwasher.ino')),
 'wasm':base64.b64encode(open(os.path.join(here,'..','sim','sim.wasm'),'rb').read()).decode(),'jets':json.dumps(js,separators=(',',':')),
 'n':str(len(js)),'flow':f'{Q:.0f}','head':f'{H:.1f}','each':f'{Q/len(js):.2f}','speed':f'{(2*9.81*H)**.5:.1f}'}
t=rd('template.html')
for k,x in v.items(): t=t.replace('{{'+k+'}}',x)
assert '{{' not in t, t[t.index('{{'):][:60]
open(os.path.join(here,'..','index.html'),'w',encoding='utf8').write(t); print('index.html',len(t)//1024,'KB, total $',round(total,2))
