import random,time,csv,statistics as st, pathlib, tracemalloc, math
from fractions import Fraction
P=pathlib.Path(__file__).parent
# integer probability weights (denominator 100), exact rational tie breaking
METHODS=['scan','indexed','cached','incremental']
def run(rules,p,c,w,b,m):
 t=time.perf_counter_ns(); n=len(p); idx=[[] for _ in p]; rem=[dict(r) for r in rules]; active=[True]*len(rules); scores=[0]*n
 for j,r in enumerate(rules):
  for q,v in r:idx[q].append(j)
 def val(q,v,k):return 100 if k==1 else (100-p[q] if v else p[q])
 def add(j,sign):
  if active[j]:
   for q,v in rem[j].items():scores[q]+=sign*val(q,v,len(rem[j]))
 if m=='incremental':
  for j in range(len(rules)):add(j,1)
 init=time.perf_counter_ns()-t;t=time.perf_counter_ns();seen=set();seq=[];spent=0
 while True:
  qs=[q for q in range(n) if q not in seen and c[q]<=b-spent]
  if not qs:break
  if m=='cached':
   scores=[0]*n
   for j in range(len(rules)):add(j,1)
  def score(q):
   if m in ('cached','incremental'):return scores[q]
   js=range(len(rules)) if m=='scan' else idx[q]
   return sum(val(q,rem[j][q],len(rem[j])) for j in js if active[j] and q in rem[j])
  best=-1; s=0
  for q in qs:
   v=score(q)
   if v and (best<0 or v*c[best]>s*c[q]):best=q;s=v
  if best<0:break
  q=best;seen.add(q);seq.append(q);spent+=c[q]
  for j in idx[q]:
   if not active[j]:continue
   if m=='incremental':add(j,-1)
   v=rem[j].pop(q)
   if v!=w[q] or not rem[j]:active[j]=False
   if m=='incremental':add(j,1)
 elapsed=time.perf_counter_ns()-t
 # independent final resolution check
 obs={q:w[q] for q in seq}; resolved=sum(any(q in obs and obs[q]!=v for q,v in r) or all(q in obs for q,v in r) for r in rules)
 assert resolved==sum(not a for a in active)
 return (tuple(seq),resolved,spent),init,elapsed
rows=[]; mem=[]
for n in (32,64,128):
 for fam in ('uniform','hub'):
  for seed in range(7301,7306):
   rng=random.Random(seed);p=[rng.randint(15,85) for _ in range(n)];c=[rng.randint(1,5) for _ in p];rules=[]
   for j in range(n*2):
    ids=rng.sample(range(n),4) if fam=='uniform' else [rng.randrange(n//8)]+rng.sample(range(n//8,n),3)
    rules.append(tuple((q,rng.randrange(2)) for q in ids))
   w=[int(rng.randrange(100)<x) for x in p];b=sum(c)//8
   ref=None
   for rep in range(3):
    order=METHODS.copy();rng.shuffle(order)
    for m in order:
     out,i,t=run(rules,p,c,w,b,m)
     if ref is None:ref=out
     assert out==ref
     rows.append([n,fam,seed,rep,m,b,out[1],out[2],';'.join(map(str,out[0])),i/1e6,t/1e6])
   for m in METHODS:
    tracemalloc.start();out,_,_=run(rules,p,c,w,b,m);_,peak=tracemalloc.get_traced_memory();tracemalloc.stop();assert out==ref;mem.append([n,fam,seed,m,peak])
def write(name,header,rows):
 with (P/name).open('w') as f:wr=csv.writer(f);wr.writerow(header);wr.writerows(rows)
write('raw.csv',['atoms','family','seed','rep','method','budget','resolved','spent','sequence','init_ms','selection_ms'],rows)
write('memory.csv',['atoms','family','seed','method','peak_bytes'],mem)
paired=[]
for n in (32,64,128):
 for fam in ('uniform','hub'):
  for seed in range(7301,7306):
   vals=[]
   for m in METHODS:
    rr=[r for r in rows if r[:3]==[n,fam,seed] and r[4]==m];vals.append(st.median(r[9]+r[10] for r in rr))
   paired.append([n,fam,seed,*vals])
write('paired.csv',['atoms','family','seed',*METHODS],paired)
for m in METHODS:
 k=3+METHODS.index(m);print(m,sum(r[k] for r in paired),st.mean(r[4] for r in mem if r[3]==m)/1024)
for n in (32,64,128):
 rr=[r for r in paired if r[0]==n];print(n,[round(sum(r[k] for r in rr)/sum(r[6] for r in rr),3) for k in (3,4,5)])
rng=random.Random(42);seeds=list(range(7301,7306));boot=[]
for _ in range(5000):
 rr=[r for s in rng.choices(seeds,k=5) for r in paired if r[2]==s];boot.append(sum(r[5] for r in rr)/sum(r[6] for r in rr))
print('CI cached/incremental',sorted(boot)[125],sorted(boot)[4875]);print('wins',sum(r[5]>r[6] for r in paired));print('resolution',st.mean(r[6]/(2*r[0]) for r in rows if r[3]==0 and r[4]=='scan'))
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(6,3.5));ns=[32,64,128]
for k,m in enumerate(METHODS):ax.plot(ns,[st.median(r[3+k] for r in paired if r[0]==n) for n in ns],marker='o',label=m,color=['#4477AA','#EE6677','#228833','#AA3377'][k])
ax.set(xlabel='Atomic predicates',ylabel='Median total time (ms)',yscale='log');ax.legend(frameon=False);fig.tight_layout();fig.savefig(P/'timing.png',dpi=600);fig.savefig(P/'timing.svg')
