"""build.py - compiles and runs the firmware tests, then builds the simulator web page.
   pip install ziglang numpy scipy      (ziglang is a C++ compiler that installs like any Python package)
   python3 sim/build.py"""
import base64, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, 'design'))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); os.makedirs(os.path.join(ROOT, 'web'), exist_ok=True)
path = lambda *a: os.path.join(HERE, *a)
zig = [sys.executable, '-m', 'ziglang', 'c++', '-O2']
exe = path('out', 'test_cycle' + ('.exe' if os.name == 'nt' else ''))
subprocess.run(zig + ['-std=c++17', path('test_cycle.cpp'), '-o', exe], check=True)
runs = [subprocess.Popen([exe])] + [subprocess.Popen([exe, 'fuzz', str(n)]) for n in range(1, 5)]      # 4 x 500 random sequences
ok = not any([r.wait() for r in runs])
subprocess.run(zig + ['-target', 'wasm32-wasi', '-mexec-model=reactor', '-fno-exceptions', '-fno-rtti', '-Wl,--export-dynamic', '-Wl,-s', path('wasm.cpp'), '-o', path('out', 'sim.wasm')], check=True)

import numpy as np, geometry as G, jets as J
from scipy.spatial import ConvexHull
from run import all_holes
hull = lambda p: [[round(float(a), 1) for a in q] for q in p[ConvexHull(p).vertices]]
S = J.Scene(); rng = np.random.default_rng(4); scene = dict(pieces=[], jets=[], spots=[])
for q in S.pcs:
    p = q.points(); scene['pieces'].append(dict(k=q.kind if q.kind in ('plate', 'bowl', 'cup') else 'cutlery', xz=hull(p[:, [0, 2]]), yz=hull(p[:, [1, 2]]), end=q.i == 0))
    for r in rng.choice(p, 4 if q.kind in ('plate', 'bowl') else 1): scene['spots'].append([round(float(a)) for a in r])
for pipe, x, a, d, w in all_holes():
    o, dv = S.nozzle(pipe, x, a); h = S.cast(o, dv, 4.1 if pipe[0] == 'B' else 3.5); scene['jets'].append([pipe] + [round(float(v), 1) for v in (x, o[1], o[2], h[1][1], h[1][2])])
rng.shuffle(scene['spots'])
html = open(path('page.html'), encoding='utf-8').read().replace('/*SCENE*/null', json.dumps(scene, separators=(',', ':'))).replace('/*WASM*/', base64.b64encode(open(path('out', 'sim.wasm'), 'rb').read()).decode())
out = os.path.join(ROOT, 'web', 'dishwasher.html'); open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, len(html)//1024, 'KB'); sys.exit(not ok)
