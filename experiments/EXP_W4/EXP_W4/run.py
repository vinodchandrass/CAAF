import random,csv,collections,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
rows=[]
# Integer event ticks; decision 0, commit 20. Changes occur before reads at same tick.
# Version checks cover both authority and eligibility; ABA changes increment version.
for seed in range(4101,4111):
 r=random.Random(seed)
 for family in ['stable','revocation','context','both','transient','irrelevant']:
  for rep in range(200):
   events=[]
   if family in ('revocation','both'): events.append((r.randint(1,20),'authority',False))
   if family in ('context','both'): events.append((r.randint(1,20),'eligible',False))
   if family=='transient':
    t=r.randint(1,19); events.extend([(t,'eligible',False),(r.randint(t+1,20),'eligible',True)])
   if family=='irrelevant': events.append((r.randint(1,20),'other',False))
   events.sort()
   def snapshot(t):
    state={'authority':True,'eligible':True}; version=0
    for tick,key,val in events:
     if tick<=t and key in state: state[key]=val; version+=1
    return all(state.values()),version
   # Separate reference: replay actual events through commitment.
   auth=elig=True
   for _,key,val in events:
    if key=='authority': auth=val
    if key=='eligible': elig=val
   valid=auth and elig
   for method in ['T0','T1','T2','T3','T4']:
    checks={'T0':[0],'T1':[0,5,10,15],'T2':[0,19],'T3':[0,20],'T4':[0,19]}[method]
    ok,ver=snapshot(checks[-1]); reads=len(checks)
    if method=='T4': ok=ok and ver==snapshot(20)[1]; reads+=1
    rows.append(dict(seed=seed,family=family,rep=rep,events=json.dumps(events),method=method,valid=int(valid),commit=int(ok),checks=reads))
with open(P/'cases.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
results=[]
for m in ['T0','T1','T2','T3','T4']:
 a=[x for x in rows if x['method']==m]; n=len(a); inv=sum(not x['valid'] for x in a); fa=sum(x['commit'] and not x['valid'] for x in a); fr=sum(not x['commit'] and x['valid'] for x in a)
 results.append(dict(method=m,n=n,invalid=inv,valid=n-inv,invalid_commits=fa,valid_blocked=fr,valid_commits=n-inv-fr,FAR=fa/inv,FRR=fr/(n-inv),mean_checks=sum(x['checks'] for x in a)/n))
assert results[3]['invalid_commits']==results[3]['valid_blocked']==results[4]['invalid_commits']==0
with open(P/'results.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
fig,ax=plt.subplots(figsize=(7,4)); x=range(5); ax.bar([i-.18 for i in x],[100*a['FAR'] for a in results],.36,label='Invalid commitments',color='#CC6677');ax.bar([i+.18 for i in x],[100*a['FRR'] for a in results],.36,label='Valid actions blocked',color='#4477AA');ax.set_xticks(list(x),[a['method'] for a in results]);ax.set_ylabel('Class-conditional rate (%)');ax.legend(frameon=False);ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(P/'temporal.png',dpi=600);fig.savefig(P/'temporal.svg');print(json.dumps(results,indent=2))
