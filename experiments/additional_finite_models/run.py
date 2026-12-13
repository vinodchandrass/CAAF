import csv, random, time, statistics, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from R18_SAT_Evaluator import verdict
P=Path(__file__).parent
def save(name,rows):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# W10: linear-size definitional CNF, conjunction of disjunctions; analytical oracle.
rows=[]
for n in (8,16,32,64,128,256):
 for seed in range(101,111):
  rng=random.Random(seed); groups=[(i,i+1) for i in range(1,n+1,2)]; p=n+len(groups)+1; cnf=[]; aux=[]
  for j,(a,b) in enumerate(groups,n+1):
   aux.append(j);cnf.extend([[-a,j],[-b,j],[a,b,-j]])
  cnf.extend([[-p,j] for j in aux]);cnf.append([p]+[-j for j in aux])
  for mode in ('supported','refuted','unresolved','inconsistent'):
   obs={a:True for a,b in groups} if mode=='supported' else {groups[0][0]:False,groups[0][1]:False} if mode=='refuted' else {}
   units=[[i if v else -i] for i,v in obs.items()];units+=([[1],[-1]] if mode=='inconsistent' else [])
   rng.shuffle(units); times=[]
   for _ in range(3):
    t=time.perf_counter_ns(); actual=verdict(cnf+units,p);times.append((time.perf_counter_ns()-t)/1e6)
   assert actual==mode
   rows.append(dict(n=n,seed=seed,mode=mode,clauses=len(cnf)+len(units),median_ms=statistics.median(times),actual=actual))
save('W10_scaling.csv',rows)
# W11: exhaustive two-sensor Boolean observations, shared compromise vs independent compromise.
from itertools import product
rows=[]
for truth in (False,True):
 for a,b in product((-1,0,1),repeat=2):
  for policy,hyp in [('trust_all',[()]),('one_fault',[(),(0,),(1,)]),('shared_fault',[(),(0,1)])]:
   feasible={v for v in (False,True) if any(all(i in h or o==0 or (o==1)==v for i,o in enumerate((a,b))) for h in hyp)}
   result='inconsistent' if not feasible else 'unresolved' if len(feasible)==2 else 'supported' if True in feasible else 'refuted'
   rows.append(dict(truth=int(truth),sensor_a=a,sensor_b=b,policy=policy,actual_in_model=int(truth in feasible),verdict=result,wrong_definite=int((result=='supported' and not truth) or (result=='refuted' and truth))))
save('W11_robustness.csv',rows)
# W12: matched event traces, varying lag and event count; event before read at same tick.
rows=[]
for seed in range(4101,4111):
 for count in (1,2,4,8):
  rng=random.Random(seed+100*count)
  for rep in range(200):
   events=sorted(rng.randint(1,20) for _ in range(count)); valid=count%2==0
   for lag in (0,1,2,5,10,20):
    seen=sum(t<=20-lag for t in events); ok=seen%2==0
    for method,commit in [('snapshot',ok),('version_guard',ok and seen==count),('atomic',valid)]:
     rows.append(dict(seed=seed,count=count,rep=rep,lag=lag,method=method,valid=int(valid),commit=int(commit)))
save('W12_temporal.csv',rows)
