from engine import *
import numpy as np
rows=[]; methods=['flat_counter','graph_counter','flat_indexed','graph_incremental']
for n,s,b,mode,seed in itertools.product((64,256),(1,4,16),(1,8),('uniform','hotspot'),range(101,106)):
 r=random.Random(seed+n*10000+s*100+b);perm=list(range(n));r.shuffle(perm);groups=[tuple(perm[i:i+4]) for i in range(0,n,4)];g=len(groups);roots=[tuple((i+j)%g for j in range(4)) for i in range(g) for _ in range(s)];x=[r.randrange(3) for _ in range(n)];pool=list(range(n)) if mode=='uniform' else perm[:max(8,n//8)];updates=[[(i,r.randrange(3)) for i in r.sample(pool,b)] for _ in range(60)];flat=[set(itertools.chain.from_iterable(groups[j] for j in rr)) for rr in roots];xx=x.copy();ref=[]
 for u in updates:
  for i,v in u:xx[i]=v
  ref.append(tuple(min(xx[i] for i in rr) for rr in flat))
 for rep in range(3):
  order=methods.copy();r.shuffle(order)
  for m in order:
   t=time.perf_counter_ns();e=Engine(x,groups,roots,m);init=time.perf_counter_ns()-t;t=time.perf_counter_ns();out=[e.update(u) for u in updates];elapsed=time.perf_counter_ns()-t;assert out==ref
   rows.append(dict(n=n,share=s,batch=b,mode=mode,seed=seed,rep=rep,method=m,init_ns=init,update_ns=elapsed,work=e.work))
with open(P/'raw.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
import pandas as pd
d=pd.DataFrame(rows);a=d.groupby(['n','share','batch','mode','seed','method']).update_ns.median().unstack();a.to_csv(P/'paired.csv');rng=np.random.default_rng(42);blocks=a.groupby('seed').sum();v=blocks[['flat_counter','graph_counter']].to_numpy();boot=v[rng.integers(0,len(v),(5000,len(v)))].sum(axis=1);print('rows',len(d),'scenarios',len(a),'ratio',v[:,0].sum()/v[:,1].sum(),'interval',np.quantile(boot[:,0]/boot[:,1],[.025,.975]));print(a.groupby('share').sum().to_string());print(a.groupby('mode').sum().to_string());print('wins',sum(a.graph_counter<a.flat_counter));fig,ax=plt.subplots(figsize=(6,4));z=a.groupby('share').sum();ax.plot(z.index,z.flat_counter/z.graph_counter,marker='o',color='#4477AA');ax.axhline(1,color='gray',linestyle='--');ax.set(xlabel='Root replication factor',ylabel='Aggregate paired speedup',xticks=[1,4,16]);fig.tight_layout();fig.savefig(P/'speedup.png',dpi=600);fig.savefig(P/'speedup.svg')
