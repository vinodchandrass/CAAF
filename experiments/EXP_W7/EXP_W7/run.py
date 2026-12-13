import itertools as it, functools as ft, random, csv
from pathlib import Path
import matplotlib.pyplot as plt
p=Path(__file__).parent
# Six relevant predicates, two nuisance observations. Three properties.
worlds=list(it.product((0,1),repeat=8))
labels=[(a and b, b and c and d, e and (not c or f)) for a,b,c,d,e,f,g,h in worlds]
cost=(2,2,1,3,2,1,1,1)
methods=['random','fixed','cheap','pair_greedy','resolution_greedy','optimal','dependency']
@ft.lru_cache(None)
def compatible(o):return tuple(i for i,w in enumerate(worlds) if all(x==-1 or x==y for x,y in zip(o,w)))
@ft.lru_cache(None)
def resolved(o):
 s=compatible(o);return sum(len({labels[i][j] for i in s})==1 for j in range(3))
def child(o,q,v):return o[:q]+(v,)+o[q+1:]
def options(o,b):return [q for q,x in enumerate(o) if x==-1 and cost[q]<=b]
def exp(o,q,fn):return sum(fn(child(o,q,v)) for v in (0,1))/2
@ft.lru_cache(None)
def pairs(o):
 s=compatible(o);n=len(s);return sum((k:=sum(labels[i][j] for i in s))*(n-k) for j in range(3))
@ft.lru_cache(None)
def optimal(o,b):
 return max([resolved(o)]+[exp(o,q,lambda z:optimal(z,b-cost[q])) for q in options(o,b)])
deps=[{0,1},{1,2,3},{2,4,5}]
@ft.lru_cache(None)
def choose(o,b,m):
 qs=options(o,b)
 if not qs or resolved(o)==3:return -1
 if m=='fixed':return qs[0]
 if m=='cheap':return min(qs,key=lambda q:cost[q])
 if m=='optimal':return max(qs,key=lambda q:exp(o,q,lambda z:optimal(z,b-cost[q])))
 if m=='resolution_greedy':return max(qs,key=lambda q:(exp(o,q,resolved)-resolved(o))/cost[q])
 if m=='pair_greedy':return max(qs,key=lambda q:(pairs(o)-2*exp(o,q,pairs))/cost[q])
 s=compatible(o);active=[j for j in range(3) if len({labels[i][j] for i in s})>1]
 return max(qs,key=lambda q:sum(q in deps[j] for j in active)/cost[q])
rows=[]
for b in (2,4,6,8,10):
 for m in methods:
  for i,w in enumerate(worlds):
   for rep in range(10 if m=='random' else 1):
    rng=random.Random(7100+i*100+rep);o=(-1,)*8;left=b
    while options(o,left) and resolved(o)<3:
     q=rng.choice(options(o,left)) if m=='random' else choose(o,left,m)
     o=child(o,q,w[q]);left-=cost[q]
    for j in range(3):
     vals={labels[k][j] for k in compatible(o)}
     assert len(vals)!=1 or labels[i][j] in vals
    rows.append((b,m,i,rep,resolved(o),b-left))
with (p/'cases.csv').open('w') as f:
 a=csv.writer(f);a.writerow(['budget','method','world','rep','resolved_properties','spent']);a.writerows(rows)
results=[]
for b in (2,4,6,8,10):
 for m in methods:
  s=[r for r in rows if r[:2]==(b,m)];results.append((b,m,len(s),sum(r[4] for r in s)/len(s)/3*100,sum(r[5] for r in s)/len(s)))
with (p/'results.csv').open('w') as f:
 a=csv.writer(f);a.writerow(['budget','method','cases','resolution_percent','mean_cost']);a.writerows(results)
fig,ax=plt.subplots(figsize=(7,4.5));colors=['#999999','#4477AA','#66CCEE','#CC6677','#AA3377','#228833','#EE7733']
for m,c in zip(methods,colors):
 s=[r for r in results if r[1]==m];ax.plot([r[0] for r in s],[r[3] for r in s],marker='o',label=m,color=c)
ax.set(xlabel='Evidence budget (synthetic cost units)',ylabel='Resolved properties (%)',ylim=(0,105));ax.legend(frameon=False,fontsize=8,ncol=2);fig.tight_layout();fig.savefig(p/'resolution.png',dpi=600);fig.savefig(p/'resolution.svg')
for r in results:print(r)
print('rows',len(rows))
