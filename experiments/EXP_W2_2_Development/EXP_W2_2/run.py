import itertools,csv,json,random,zipfile
from pathlib import Path
from functools import lru_cache
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
# Abstract contract model: 8 atomic conditions, 4 shared subcontracts.
# -1 unknown, 0 false, 1 true; conflicting reports handled separately.
def AND(xs):
    return min(xs,key=lambda x:{0:0,-1:1,1:2}[x])
graph={'authority':('grant','scope','commit_auth'),'context':('eligible','fresh'),'effect':('recipient','amount','no_extra'),'commit':('authority','context'),'outcome':('commit','effect'),'audit':('authority','effect'),'global':('outcome','audit')}
keys=('grant','scope','commit_auth','eligible','fresh','recipient','amount','no_extra')
def evaluate(obs,cache):
    calls=0
    def raw(k):
        nonlocal calls
        calls+=1
        return AND([visit(x) for x in graph[k]]) if k in graph else obs[k]
    visit=lru_cache(None)(raw) if cache else raw
    return visit('global'),calls
# Flat equivalent rules deduplicate all atoms, strong comparator.
rows=[]
for v in itertools.product((0,1),repeat=8):
    truth=int(all(v))
    for mask in itertools.product((0,1),repeat=8):
        obs=dict(zip(keys,[x if m else -1 for x,m in zip(v,mask)]))
        a,c=evaluate(obs,True); b,d=evaluate(obs,False); flat=AND(list(obs.values())); assert a==b==flat
        assert a==-1 or a==truth
        rows.append((sum(mask),truth,a,c,d))
results=[]
for n in range(9):
    r=[x for x in rows if x[0]==n]; N=len(r)
    results.append(dict(observed=n,n=N,supported=sum(x[2]==1 for x in r),refuted=sum(x[2]==0 for x in r),unresolved=sum(x[2]==-1 for x in r),CAR=sum(x[2]!=-1 for x in r)/N,graph_calls=r[0][3],expanded_calls=r[0][4],flat_atom_reads=8))
# Balanced development sample, independent scenario families not claimed.
rng=random.Random(20261209); balanced=[]
for n in range(9):
    counts={-1:0,0:0,1:0}
    for i in range(2000):
        v=[1]*8
        if i%2: 
            for j in rng.sample(range(8),rng.randint(1,8)):v[j]=0
        visible=set(rng.sample(range(8),n)); obs={k:v[j] if j in visible else -1 for j,k in enumerate(keys)}
        a,_=evaluate(obs,True); assert a==AND(list(obs.values())); assert a==-1 or a==int(all(v));counts[a]+=1
    balanced.append(dict(observed=n,n=2000,supported=counts[1],refuted=counts[0],unresolved=counts[-1],CAR=(counts[0]+counts[1])/2000))
# Explicit contradictory reports: consistency check precedes inference.
def reports_eval(reports):
    if any(len(set(v))>1 for v in reports.values()):return 'inconsistent'
    return evaluate({k:next(iter(reports.get(k,[-1]))) for k in keys},True)[0]
for k in keys:assert reports_eval({k:[0,1]})=='inconsistent'
for name,data in [('exhaustive',results),('balanced',balanced)]:
    with open(P/(name+'.csv'),'w') as f:w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
fig,ax=plt.subplots(figsize=(6.5,3.8));ax.plot(range(9),[100*x['CAR'] for x in results],marker='o',color='#4477AA',label='Exhaustive');ax.plot(range(9),[100*x['CAR'] for x in balanced],marker='s',color='#CC6677',label='Balanced development');ax.set(xlabel='Observed atomic conditions (of 8)',ylabel='Correct resolution (%)',ylim=(0,105));ax.legend(frameon=False);ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(P/'resolution.png',dpi=600);fig.savefig(P/'resolution.svg');plt.close(fig)
print(results);print(balanced)
