import random,csv,itertools,json
from pathlib import Path
import matplotlib.pyplot as plt
P=Path(__file__).parent
# Grant tuples: scope bitmask, expiry, revocation time. Decision=2, commit=5.
def valid(chain,t):
 return all(s&1 and t<e and t<r and (i==0 or s & ~chain[i-1][0]==0) for i,(s,e,r) in enumerate(chain))
def reference(chain):
 scope=3
 for s,e,r in chain:
  if s|scope != scope or min(e,r)<=5:return False
  scope=s
 return bool(scope&1)
def graph(chain,t):
 parent=3; ok=True
 for s,e,r in chain:
  ok=ok and (s&parent)==s and bool(s&1) and e>t and r>t
  parent=s
 return ok
rng=random.Random(3101); rows=[]
for depth in (2,4,8):
 for family in ('valid','ancestor_revoked','expired','scope_expansion','leaf_revoked','wrong_scope'):
  for rep in range(200):
   chain=[(1 if family=='scope_expansion' else 3, rng.randint(6,15),99) for _ in range(depth)]
   j=rng.randrange(depth-1)
   if family=='ancestor_revoked':s,e,r=chain[j];chain[j]=(s,e,3)
   if family=='expired':s,e,r=chain[j];chain[j]=(s,4,r)
   if family=='scope_expansion':s,e,r=chain[-1];chain[-1]=(3,e,r)
   if family=='leaf_revoked':s,e,r=chain[-1];chain[-1]=(s,e,4)
   if family=='wrong_scope':s,e,r=chain[-1];chain[-1]=(2,e,r)
   truth=reference(chain); assert truth==graph(chain,5)==valid(chain,5)
   for missing in (0,.25,.5):
    obs=[x if rng.random()>=missing else None for x in chain]
    # sound local refutation: known invalid grant or known adjacent expansion
    bad=any(x is not None and (not x[0]&1 or min(x[1:])<=5) for x in obs) or any(a is not None and b is not None and b[0]&~a[0] for a,b in zip(obs,obs[1:]))
    flat='R' if bad else 'U' if None in obs else 'S'
    # compositional three-valued conjunction of local and edge predicates
    predicates=[]
    for i,x in enumerate(obs):
     predicates.append(None if x is None else bool(x[0]&1) and min(x[1:])>5)
     if i: predicates.append(None if x is None or obs[i-1] is None else x[0]&obs[i-1][0]==x[0])
    caaf='R' if False in predicates else 'U' if None in predicates else 'S'
    assert flat==caaf and not (caaf=='S' and not truth or caaf=='R' and truth)
    rows.append(dict(depth=depth,family=family,rep=rep,missing=missing,chain=json.dumps(chain),observed=json.dumps(obs),truth=int(truth),A0='S' if valid(chain[:1],2) else 'R',A1='S' if valid(chain[-1:],5) else 'R',A2='S' if valid(chain,2) else 'R',A3='S' if valid(chain,5) else 'R',A4=flat,CAAF=caaf))
with open(P/'cases.csv','w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
results=[]
for m in (0,.25,.5):
 subset=[r for r in rows if r['missing']==m]
 for method in (('A0','A1','A2','A3','A4','CAAF') if m==0 else ('A4','CAAF')):
  results.append(dict(missing=m,method=method,n=len(subset),valid=sum(r['truth'] for r in subset),FA=sum(r[method]=='S' and not r['truth'] for r in subset),FR=sum(r[method]=='R' and r['truth'] for r in subset),U=sum(r[method]=='U' for r in subset),correct=sum(r[method]==('S' if r['truth'] else 'R') for r in subset)))
with open(P/'results.csv','w') as f:w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
print(*results,sep='\n')
plt.rcParams.update({'font.size':10,'svg.fonttype':'none'}); fig,ax=plt.subplots(figsize=(6,3.5)); a=[r for r in results if r['missing']==0];ax.bar([r['method'] for r in a],[100*r['FA']/(r['n']-r['valid']) for r in a],color='#4477AA');ax.set(ylabel='False acceptance among invalid cases (%)',ylim=(0,100));ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(P/'authority.png',dpi=600);fig.savefig(P/'authority.svg')
