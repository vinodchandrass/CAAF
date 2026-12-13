import itertools as it, csv, json
from pathlib import Path
from collections import defaultdict
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
names=['decision','initial_authority','precheck','command','intended_effect','commit_authority','commit_context','no_hidden_effect']
# Binary abstract history: each bit represents a separately specified invariant.
H=list(it.product([0,1],repeat=8))
y=[int(all(h)) for h in H]
# Independent oracle expressed as violation enumeration.
assert y==[int(not any(v==0 for v in h)) for h in H]
def evaluate(cols):
 g=defaultdict(list)
 for i,h in enumerate(H):g[tuple(h[j] for j in cols)].append(i)
 pred={i:('supported' if all(y[k] for k in ids) else 'refuted' if not any(y[k] for k in ids) else 'unresolved') for ids in g.values() for i in ids}
 return dict(classes=len(g),mixed_classes=sum(len({y[k] for k in ids})>1 for ids in g.values()),ambiguous_pairs=sum(sum(y[k] for k in ids)*sum(1-y[k] for k in ids) for ids in g.values()),supported=sum(v=='supported' for v in pred.values()),refuted=sum(v=='refuted' for v in pred.values()),unresolved=sum(v=='unresolved' for v in pred.values()),false_assurance=sum(v=='supported' and not y[i] for i,v in pred.items()),false_refutation=sum(v=='refuted' and y[i] for i,v in pred.items())),pred
configs={'Final state':(4,), 'Local checks':tuple(range(5)), 'Commit authority':tuple(range(6)), 'Commit context':tuple(range(7)), 'Full dependencies':tuple(range(8))}
rows=[dict(configuration=n,**evaluate(c)[0]) for n,c in configs.items()]
# All nested subset refinements, including empty observations.
subsets=[s for k in range(9) for s in it.combinations(range(8),k)]
cache={s:evaluate(s) for s in subsets}; checks=0
for s in subsets:
 for j in set(range(8))-set(s):
  t=tuple(sorted((*s,j))); a,b=cache[s][1],cache[t][1]
  assert all(a[i]=='unresolved' or a[i]==b[i] for i in range(len(H))); checks+=len(H)
# Additional audit candidates: individual checks cost 2,3,4; combined cost 10; partial pair audit cost 6.
qs=[('authority',2,(5,)),('context',3,(6,)),('hidden_effect',4,(7,)),('combined',10,(5,6,7)),('authority_context',6,(5,6))]
opts=[]
for k in range(6):
 for ss in it.combinations(qs,k):
  cols=tuple(sorted(set(range(5)).union(*(set(q[2]) for q in ss))))
  if evaluate(cols)[0]['unresolved']==0:opts.append((sum(q[1] for q in ss),[q[0] for q in ss]))
opts.sort(); local_false=sum(all(h[:5]) and not yy for h,yy in zip(H,y))
with (P/'trajectories.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['id',*names,'valid']);w.writerows((i,*h,y[i]) for i,h in enumerate(H))
with (P/'results.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
summary=dict(trajectories=len(H),valid=sum(y),invalid=len(H)-sum(y),local_binary_false_accepts=local_false,refinement_checks=checks,subset_count=len(subsets),minimum_cost=opts[0],feasible_subsets=len(opts),results=rows)
(P/'summary.json').write_text(json.dumps(summary,indent=2))
fig,ax=plt.subplots(figsize=(7,3.8)); left=[0]*len(rows)
for key,color in [('refuted','#4477AA'),('supported','#228833'),('unresolved','#CCBB44')]:
 vals=[r[key] for r in rows];ax.barh(list(configs),vals,left=left,label=key.capitalize(),color=color);left=[a+b for a,b in zip(left,vals)]
ax.invert_yaxis();ax.set_xlabel('Number of trajectories');ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=3,frameon=False);fig.tight_layout();fig.savefig(P/'resolution.png',dpi=600);fig.savefig(P/'resolution.svg');plt.close(fig)
print(json.dumps(summary,indent=2))
