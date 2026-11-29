# Reimplemented encoder geometry (for the protocol review)

A numpy reimplementation of Maxim `0dd412e4` `similarity/encoder.py::_stable_basis` and `_sensor_embed` (ungained), written by the protocol reviewer and rerun by the author on 2026-11-25. It previews geometry only; it is not Maxim's behaviour. `sd = 1/4.65` is the tight range (1st to 99th percentile of a normal), `0.08` the loose one.

```python
# Reimplementation of Maxim 0dd412e4 _stable_basis/_sensor_embed (ungained), for geometry only.
import hashlib, numpy as np
def basis(name, salt, dim=384):
    seed = hashlib.sha256(f"{salt}:{name}".encode()).digest(); out=[]; c=0
    while len(out)<dim:
        for b in hashlib.sha256(seed+c.to_bytes(4,"big")).digest():
            out.append(b/127.5-1.0)
            if len(out)>=dim: break
        c+=1
    return np.array(out)
names=["height","shoulder","pitch","hue","light","gait","hair","build","stride","head"]
L={n:basis(n,"low") for n in names}; H={n:basis(n,"high") for n in names}
def emb(v, ns): return sum((1-v[i])*L[n]+v[i]*H[n] for i,n in enumerate(ns))
def cos(a,b): return a@b/np.linalg.norm(a)/np.linalg.norm(b)
rng=np.random.default_rng(0)
for N in (4,6,10):
  ns=names[:N]
  for label,sd in (("tight",1/4.65),("loose",0.08)):
    P=200; z=rng.standard_normal((P,N)); v=np.clip(0.5+sd*z,0,1)
    E=[emb(x,ns) for x in v]
    btw=[cos(E[i],E[j]) for i in range(P) for j in range(i+1,P)]
    out=f"N={N} {label}: between mean={np.mean(btw):.3f} p10={np.percentile(btw,10):.3f} p90={np.percentile(btw,90):.3f} frac>=0.85={np.mean(np.array(btw)>=0.85):.2f}"
    for sw in (0.1,0.4):
      w=[cos(E[i],emb(np.clip(v[i]+sd*sw*rng.standard_normal(N),0,1),ns)) for i in range(P)]
      out+=f" | within sw={sw}: p10={np.percentile(w,10):.3f}"
    print(out)
print("---")
for N in (4,6,10):
  ns=names[:N]; sd=1/4.65; P=200
  v=np.clip(0.5+sd*rng.standard_normal((P,N)),0,1); E=[emb(x,ns) for x in v]
  btw=np.array([cos(E[i],E[j]) for i in range(P) for j in range(i+1,P)])
  for sw in (0.2,0.4):
    w=np.array([cos(E[i],emb(np.clip(v[i]+sd*sw*rng.standard_normal(N),0,1),ns)) for i in range(P) for _ in range(5)])
    print(N, sw, " ".join(f"t={t}: FM={np.mean(btw>=t):.3f} miss={np.mean(w<t):.3f}" for t in (0.90,0.95,0.97,0.98,0.99)))
```

Output (author's rerun):

```text
N=4 tight: between mean=0.845 p10=0.713 p90=0.954 frac>=0.85=0.55 | within sw=0.1: p10=0.999 | within sw=0.4: p10=0.974
N=4 loose: between mean=0.973 p10=0.948 p90=0.993 frac>=0.85=1.00 | within sw=0.1: p10=1.000 | within sw=0.4: p10=0.996
N=6 tight: between mean=0.846 p10=0.740 p90=0.938 frac>=0.85=0.54 | within sw=0.1: p10=0.999 | within sw=0.4: p10=0.979
N=6 loose: between mean=0.974 p10=0.954 p90=0.991 frac>=0.85=1.00 | within sw=0.1: p10=1.000 | within sw=0.4: p10=0.996
N=10 tight: between mean=0.854 p10=0.774 p90=0.925 frac>=0.85=0.57 | within sw=0.1: p10=0.999 | within sw=0.4: p10=0.981
N=10 loose: between mean=0.976 p10=0.962 p90=0.988 frac>=0.85=1.00 | within sw=0.1: p10=1.000 | within sw=0.4: p10=0.997
---
4 0.2 t=0.9: FM=0.322 miss=0.000 t=0.95: FM=0.113 miss=0.000 t=0.97: FM=0.048 miss=0.000 t=0.98: FM=0.022 miss=0.000 t=0.99: FM=0.006 miss=0.020
4 0.4 t=0.9: FM=0.322 miss=0.000 t=0.95: FM=0.113 miss=0.006 t=0.97: FM=0.048 miss=0.066 t=0.98: FM=0.022 miss=0.174 t=0.99: FM=0.006 miss=0.533
6 0.2 t=0.9: FM=0.244 miss=0.000 t=0.95: FM=0.050 miss=0.000 t=0.97: FM=0.013 miss=0.000 t=0.98: FM=0.004 miss=0.000 t=0.99: FM=0.001 miss=0.010
6 0.4 t=0.9: FM=0.244 miss=0.000 t=0.95: FM=0.050 miss=0.001 t=0.97: FM=0.013 miss=0.024 t=0.98: FM=0.004 miss=0.134 t=0.99: FM=0.001 miss=0.576
10 0.2 t=0.9: FM=0.275 miss=0.000 t=0.95: FM=0.031 miss=0.000 t=0.97: FM=0.005 miss=0.000 t=0.98: FM=0.001 miss=0.000 t=0.99: FM=0.000 miss=0.000
10 0.4 t=0.9: FM=0.275 miss=0.000 t=0.95: FM=0.031 miss=0.000 t=0.97: FM=0.005 miss=0.004 t=0.98: FM=0.001 miss=0.073 t=0.99: FM=0.000 miss=0.586
```
