import random,time,csv,statistics, pathlib, tracemalloc
import matplotlib.pyplot as plt
P=pathlib.Path(__file__).parent
# Independent Bernoulli atoms; conjunctions of signed literals. Exact local resolution.
def resolved(rule,o):
 if any(o.get(q)==1-v for q,v in rule):return True
 return all(q in o for q,v in rule)
def gain(rule,o,q,p):
 if resolved(rule,o):return 0.
 for k,v in rule:
  if k==q:
   if len(rule)-sum(k in o for k,v in rule)==1:return 1.
   return (1-p[q]) if v else p[q]
 return 0.
def run(rules,p,c,w,b,method):
 o={}; spent=0; seq=[]; idx=[[] for _ in p]
 for j,r in enumerate(rules):
  for q,v in r:idx[q].append(j)
 start=time.perf_counter_ns()
 while True:
  active=[j for j,r in enumerate(rules) if not resolved(r,o)]
  if not active:break
  qs=[q for q in range(len(p)) if q not in o and c[q]<=b-spent]
  if not qs:break
  if method=='scan':scores=[sum(gain(rules[j],o,q,p) for j in active)/c[q] for q in qs]
  else:
   aset=set(active);scores=[sum(gain(rules[j],o,q,p) for j in idx[q] if j in aset)/c[q] for q in qs]
  q=qs[max(range(len(qs)),key=lambda i:scores[i])]
  if max(scores)==0:break
  o[q]=w[q];spent+=c[q];seq.append(q)
 elapsed=time.perf_counter_ns()-start
 return tuple(seq),sum(resolved(r,o) for r in rules),spent,elapsed
rows=[]
for n in (32,64,128):
 for family in ('uniform','hub'):
  for seed in range(7201,7204):
   rng=random.Random(seed);p=[rng.uniform(.15,.85) for _ in range(n)];c=[rng.randint(1,5) for _ in p];rules=[]
   for j in range(n*2):
    ids=rng.sample(range(n),4) if family=='uniform' else [rng.randrange(n//8)]+rng.sample(range(n//8,n),3)
    rules.append(tuple((q,rng.randrange(2)) for q in ids))
   for case in range(2):
    w=[int(rng.random()<x) for x in p];b=sum(c)//8
    order=['scan','indexed'];rng.shuffle(order);out={m:run(rules,p,c,w,b,m) for m in order}
    assert out['scan'][:3]==out['indexed'][:3]
    a,z=out['scan'],out['indexed'];rows.append((n,family,seed,case,b,a[1]/len(rules),a[2],a[3]/1e6,z[3]/1e6))
with (P/'raw.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['atoms','family','seed','case','budget','resolution','spent','scan_ms','indexed_ms']);wr.writerows(rows)
for n in (32,64,128):
 s=[r for r in rows if r[0]==n];print(n,len(s),sum(r[5] for r in s)/len(s),sum(r[6] for r in s)/len(s),sum(r[7] for r in s)/sum(r[8] for r in s))
print('overall',len(rows),sum(r[7] for r in rows)/sum(r[8] for r in rows),sum(r[7]>r[8] for r in rows))
fig,ax=plt.subplots(figsize=(6,3.5));ns=[32,64,128];ax.plot(ns,[sum(r[7] for r in rows if r[0]==n)/sum(r[8] for r in rows if r[0]==n) for n in ns],marker='o',color='#4477AA');ax.axhline(1,color='#888888',linestyle='--');ax.set(xlabel='Atomic predicates',ylabel='Scan / indexed selection time');fig.tight_layout();fig.savefig(P/'speedup.png',dpi=600);fig.savefig(P/'speedup.svg')
