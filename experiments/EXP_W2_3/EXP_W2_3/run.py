import random,time,csv,itertools,statistics
from pathlib import Path
import matplotlib.pyplot as plt
P=Path(__file__).parent
rows=[]
for n in (64,256,1024):
 for fan in (2,8):
  for batch in (1,8):
   for seed in range(5):
    r=random.Random(seed); groups=[tuple(r.sample(range(n),4)) for _ in range(n)]; roots=[tuple(r.sample(range(n),fan)) for _ in range(n)]; flat=[tuple(sorted(set(itertools.chain.from_iterable(groups[g] for g in root)))) for root in roots]; ai=[set() for _ in range(n)]; gi=[set() for _ in range(n)]; fi=[set() for _ in range(n)]
    for j,g in enumerate(groups):
     for a in g: ai[a].add(j)
    for j,root in enumerate(roots):
     for g in root: gi[g].add(j)
    for j,rule in enumerate(flat):
     for a in rule: fi[a].add(j)
    initial=[r.choice((0,1,2)) for _ in range(n)]; updates=[[(a,r.choice((0,1,2))) for a in r.sample(range(n),batch)] for _ in range(100)]; reference=[]
    for method in ('flat_full','flat_indexed','graph_full','graph_incremental'):
     x=initial.copy(); gv=[min(x[a] for a in g) for g in groups]; y=[min(x[a] for a in rule) for rule in flat]; work=0; start=time.perf_counter_ns(); outputs=[]
     for update in updates:
      changed={a for a,v in update if x[a]!=v}
      for a,v in update:x[a]=v
      if method.startswith('flat'):
       affected=range(n) if method=='flat_full' else set().union(*(fi[a] for a in changed));
       for j in affected: y[j]=min(x[a] for a in flat[j]); work+=len(flat[j])
      else:
       affected=range(n) if method=='graph_full' else set().union(*(ai[a] for a in changed)); cg=set()
       for j in affected:
        v=min(x[a] for a in groups[j]); work+=4
        if v!=gv[j]:cg.add(j)
        gv[j]=v
       targets=range(n) if method=='graph_full' else set().union(*(gi[g] for g in cg))
       for j in targets:y[j]=min(gv[g] for g in roots[j]);work+=fan
      outputs.append(tuple(y))
     elapsed=(time.perf_counter_ns()-start)/1e6
     if method=='flat_full':reference=outputs
     else:assert outputs==reference
     rows.append(dict(n=n,fan=fan,batch=batch,seed=seed,method=method,reads=work,ms=elapsed))
with open(P/'results.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for m in ('flat_full','flat_indexed','graph_full','graph_incremental'):
 a=[x for x in rows if x['method']==m];print(m,sum(x['reads'] for x in a),round(sum(x['ms'] for x in a),2))
fig,ax=plt.subplots(figsize=(7,4));
for m in ('flat_full','flat_indexed','graph_full','graph_incremental'):
 ax.plot([64,256,1024],[statistics.mean(x['reads']/100 for x in rows if x['n']==n and x['method']==m) for n in (64,256,1024)],marker='o',label=m)
ax.set(xscale='log',yscale='log',xlabel='Number of atomic conditions',ylabel='Mean operand reads per update');ax.legend(frameon=False);fig.tight_layout();fig.savefig(P/'work.png',dpi=600);fig.savefig(P/'work.svg')
