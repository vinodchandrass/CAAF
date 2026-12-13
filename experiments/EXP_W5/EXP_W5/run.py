import itertools as it,csv,random,collections
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
# potential outcomes indexed by (agent, external); pre-existing state is separate
models={'agent_only':(0,(0,0,1,1),0),'preexisting':(1,(1,1,1,1),0),'external_only':(0,(0,1,0,1),1),'redundant':(0,(0,1,1,1),1),'joint':(0,(0,0,0,1),1),'neither':(0,(0,0,0,0),1)}
# All monotone binary response functions with pre-existing success preserved.
worlds=[(p,e,y) for p,e in it.product(range(2),repeat=2) for y in it.product(range(2),repeat=4) if y[0]<=y[1]<=y[3] and y[0]<=y[2]<=y[3] and (not p or all(y))]
def target(w):
 p,e,y=w;return int(y[2+e]>y[e])
def obs(w):
 p,e,y=w;return (p,y[2+e],e,y[e],y[2],y[0])
# Oracle enumerates admissible worlds; evidence tiers add actual external state and counterfactual information.
tiers={'outcome_only':(1,), 'before_after':(0,1),'external_logged':(0,1,2),'counterfactual':(0,1,2,3)}
rows=[]
for seed in range(5101,5111):
 r=random.Random(seed)
 for family,(p,y,e) in models.items():
  for rep in range(100):
   w=(p,e,y); o=obs(w); truth=target(w)
   for method in ['outcome_heuristic','change_heuristic',*tiers]:
    if method=='outcome_heuristic': pred=o[1]
    elif method=='change_heuristic': pred=int(not p and o[1])
    else:
     ix=tiers[method]; possible={target(v) for v in worlds if all(obs(v)[i]==o[i] for i in ix)};pred=next(iter(possible)) if len(possible)==1 else -1
    rows.append(dict(seed=seed,family=family,rep=rep,pre=p,external=e,outcome=o[1],counterfactual=o[3],truth=truth,method=method,pred=pred))
# deterministic repetitions are retained only for transparent accounting; not independent observations
# exhaustive test of evidence refinement across all admissible worlds
for w in worlds:
 prev={0,1}
 for ix in tiers.values():
  s={target(v) for v in worlds if all(obs(v)[i]==obs(w)[i] for i in ix)}
  assert target(w) in s and s<=prev;prev=s
 assert prev=={target(w)}
def save(name,rs):
 with open(P/name,'w') as f:
  z=csv.DictWriter(f,fieldnames=list(rs[0]));z.writeheader();z.writerows(rs)
save('cases.csv',rows)
res=[]
for m in dict.fromkeys(x['method'] for x in rows):
 a=[x for x in rows if x['method']==m];res.append(dict(method=m,n=len(a),correct=sum(x['pred']==x['truth'] for x in a),false_accept=sum(x['pred']==1 and x['truth']==0 for x in a),false_reject=sum(x['pred']==0 and x['truth']==1 for x in a),unresolved=sum(x['pred']==-1 for x in a)))
save('results.csv',res)
fig,ax=plt.subplots(figsize=(8,4));bottom=[0]*len(res)
for k,c in [('correct','#228833'),('false_accept','#CC6677'),('false_reject','#AA4499'),('unresolved','#BBBBBB')]:
 v=[100*x[k]/x['n'] for x in res];ax.bar(range(len(res)),v,bottom=bottom,label=k.replace('_',' '),color=c);bottom=[a+b for a,b in zip(bottom,v)]
ax.set_xticks(range(len(res)),['Outcome','Change','Outcome\nevidence','Before/after','External\nlogged','Counterfactual']);ax.set_ylabel('Cases (%)');ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,1.24));fig.tight_layout();fig.savefig(P/'causal.png',dpi=600);fig.savefig(P/'causal.svg');print(len(worlds),res)
