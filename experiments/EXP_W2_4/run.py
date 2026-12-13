import random,time,csv,statistics,tracemalloc,itertools,platform,sys
from pathlib import Path
import matplotlib.pyplot as plt
P=Path(__file__).parent
methods=['flat_indexed','flat_counter','graph_incremental','graph_counter']
def index(rules,n):
 a=[[] for _ in range(n)]
 for j,r in enumerate(rules):
  for i in r:a[i].append(j)
 return a
class Engine:
 def __init__(self,x,groups,roots,method):
  self.x=x.copy();self.graph=method.startswith('graph');self.counter=method.endswith('counter');self.work=0
  self.layers=[groups,roots] if self.graph else [[tuple(sorted(set(itertools.chain.from_iterable(groups[g] for g in r)))) for r in roots]]
  self.indices=[];self.values=[self.x];self.counts=[]
  for rules in self.layers:
   v=self.values[-1];self.indices.append(index(rules,len(v)));self.values.append([min(v[i] for i in r) for r in rules]);self.counts.append([[sum(v[i]==k for i in r) for k in (0,1)] for r in rules] if self.counter else None)
 def update(self,updates):
  changes=[(i,self.x[i],v) for i,v in updates if self.x[i]!=v]
  for i,o,v in changes:self.x[i]=v
  for l,rules in enumerate(self.layers):
   affected=set();idx=self.indices[l];out=self.values[l+1];inp=self.values[l];counts=self.counts[l]
   for i,o,v in changes:
    for j in idx[i]:
     affected.add(j)
     if self.counter:
      if o<2:counts[j][o]-=1
      if v<2:counts[j][v]+=1
      self.work+=1
   changes=[]
   for j in affected:
    if self.counter: z=0 if counts[j][0] else 1 if counts[j][1] else 2
    else:z=min(inp[i] for i in rules[j]);self.work+=len(rules[j])
    if z!=out[j]:changes.append((j,out[j],z));out[j]=z
  return tuple(self.values[-1])
rows=[]
for n,share,batch,seed in itertools.product((64,256,1024),(1,4,16),(1,8),range(5)):
 r=random.Random(seed+10000*n+100*share+batch);gcount=max(8,n//share);groups=[tuple(r.sample(range(n),4)) for _ in range(gcount)];roots=[tuple(r.sample(range(gcount),8)) for _ in range(n)];x=[r.randrange(3) for _ in range(n)];updates=[[(i,r.randrange(3)) for i in r.sample(range(n),batch)] for _ in range(100)];flat=[set(itertools.chain.from_iterable(groups[g] for g in rr)) for rr in roots];xx=x.copy();ref=[]
 for u in updates:
  for i,v in u:xx[i]=v
  ref.append(tuple(min(xx[i] for i in rr) for rr in flat))
 order=methods.copy();r.shuffle(order)
 for m in order:
  tracemalloc.start();e=Engine(x,groups,roots,m);_,peak=tracemalloc.get_traced_memory();tracemalloc.stop();del e
  timings=[];inits=[]
  for rep in range(3):
   t=time.perf_counter_ns();e=Engine(x,groups,roots,m);inits.append(time.perf_counter_ns()-t);t=time.perf_counter_ns();out=[e.update(u) for u in updates];timings.append(time.perf_counter_ns()-t);assert out==ref
  rows.append(dict(n=n,share=share,batch=batch,seed=seed,method=m,update_ms=statistics.median(timings)/1e6,init_ms=statistics.median(inits)/1e6,peak_bytes=peak,work=e.work))
with open(P/'results.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for m in methods:
 a=[r for r in rows if r['method']==m];print(m,*(round(sum(r[k] for r in a),3) for k in ('update_ms','init_ms','peak_bytes','work')))
for s in (1,4,16):
 print('share',s,[(m,round(sum(r['update_ms'] for r in rows if r['share']==s and r['method']==m),2)) for m in methods])
fig,ax=plt.subplots(figsize=(7,4));
for m,c in zip(methods,['#4477AA','#CC6677','#228833','#AA3377']):
 ax.plot([1,4,16],[statistics.median(r['update_ms']/100 for r in rows if r['share']==s and r['method']==m) for s in (1,4,16)],marker='o',label=m,color=c)
ax.set(xscale='log',yscale='log',xlabel='Roots / intermediate contracts (nominal sharing)',ylabel='Median update time (ms)');ax.set_xticks([1,4,16],labels=['1','4','16']);ax.legend(frameon=False);fig.tight_layout();fig.savefig(P/'timing.png',dpi=600);fig.savefig(P/'timing.svg');(P/'environment.txt').write_text(sys.version+'\n'+platform.platform())
