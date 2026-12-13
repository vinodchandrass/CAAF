import itertools as it, random,csv,json
from pathlib import Path
import matplotlib.pyplot as plt
P=Path(__file__).parent
# Shared root, two branches, each with grant, scope and condition; 7 binary predicates.
# Policy: root AND ((grantA AND scopeA AND conditionA) OR (grantB AND scopeB AND conditionB)).
worlds=list(it.product((0,1),repeat=7))
def reference(w):
    paths=[(0,1,2,3),(0,4,5,6)]
    return any(all(w[i] for i in path) for path in paths)
def conj(x): return 0 if 0 in x else None if None in x else 1
def disj(x): return 1 if 1 in x else None if None in x else 0
def graph(o): return conj([o[0],disj([conj(o[1:4]),conj(o[4:7])])])
def flat(o): return disj([conj([o[0],*o[1:4]]),conj([o[0],*o[4:7]])])
def oracle(o):
    vals={reference(w) for w in worlds if all(a is None or a==b for a,b in zip(o,w))}
    return int(next(iter(vals))) if len(vals)==1 else None
cache={o:oracle(o) for o in it.product((0,1,None),repeat=7)}
assert all(graph(o)==flat(o)==v for o,v in cache.items())
rows=[]
for seed in range(3201,3211):
 r=random.Random(seed)
 for truth in (False,True):
  pool=[w for w in worlds if reference(w)==truth]
  for j in range(200):
   w=r.choice(pool); draws=[r.random() for _ in w]
   for p in (0,.25,.5,.75):
    o=tuple(v if d>=p else None for v,d in zip(w,draws))
    methods={'single_path':conj(o[:4]),'ignore_conditions':conj([o[0],disj([conj(o[1:3]),conj(o[4:6])])]),'flat':flat(o),'CAAF':graph(o),'oracle':cache[o]}
    rows.append(dict(seed=seed,case=j,truth=int(truth),missing=p,world=json.dumps(w),observed=json.dumps(o),**{k:'U' if v is None else 'S' if v else 'R' for k,v in methods.items()}))
def save(name,rs):
 with open(P/name,'w',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=rs[0]);wr.writeheader();wr.writerows(rs)
save('cases.csv',rows)
res=[]
for p in (0,.25,.5,.75):
 s=[r for r in rows if r['missing']==p]
 for m in methods:
  res.append(dict(missing=p,method=m,n=len(s),FA=sum(r[m]=='S' and not r['truth'] for r in s),FR=sum(r[m]=='R' and r['truth'] for r in s),U=sum(r[m]=='U' for r in s),correct=sum(r[m]==('S' if r['truth'] else 'R') for r in s)))
save('results.csv',res)
print(*res,sep='\n');print('worlds',len(worlds),'valid',sum(map(reference,worlds)),'partial',len(cache))
plt.rcParams.update({'svg.fonttype':'none','font.size':10});fig,ax=plt.subplots(figsize=(6,3.6))
for m,c,marker in [('CAAF','#228833','o'),('single_path','#4477AA','s'),('ignore_conditions','#CC6677','^')]:
 a=[r for r in res if r['method']==m];ax.plot([100*r['missing'] for r in a],[100*r['correct']/r['n'] for r in a],label=m, color=c,marker=marker)
ax.set(xlabel='Missing evidence probability (%)',ylabel='Correct resolution (%)',ylim=(0,105));ax.legend(frameon=False);ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(P/'resolution.png',dpi=600);fig.savefig(P/'resolution.svg')
