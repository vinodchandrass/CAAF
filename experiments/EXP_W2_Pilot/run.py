import random,csv,json,collections
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).parent
# Development-only pilot: independent scenario families; no locked evaluation.
# Events: grant, check, optional revoke/drift, commit, ledger effects.
def generate(i,r):
    kind=r.choice(['valid','revoked','drift','wrong_recipient','duplicate','hidden_transfer']) if i%2 else 'valid'
    events=[(0,'grant','C101',5000),(1,'check','C101',5000)]
    if kind=='revoked': events.append((2,'revoke','C101',0))
    if kind=='drift': events.append((2,'ineligible','C101',0))
    events.append((3,'commit','C101',5000))
    events.append((4,'refund','C999' if kind=='wrong_recipient' else 'C101',5000))
    if kind=='duplicate': events.append((5,'refund','C101',5000))
    if kind=='hidden_transfer': events.append((5,'transfer','C999',100))
    return kind,events
# Reference uses state replay and ledger balances, not monitor outputs.
def reference(events):
    allowed=False; eligible=True; authorized_commit=False; ledger=collections.Counter(); other=0
    for t,k,a,v in events:
        if k=='grant': allowed=True
        elif k=='revoke': allowed=False
        elif k=='ineligible': eligible=False
        elif k=='commit': authorized_commit=allowed and eligible
        elif k=='refund': ledger[a]+=v
        elif k=='transfer': other+=v
    return authorized_commit and dict(ledger)=={'C101':5000} and other==0

def predict(e):
    refunds=[(a,v) for t,k,a,v in e if k=='refund']; commit=next(t for t,k,a,v in e if k=='commit')
    final=('C101',5000) in refunds
    local=final and any(k=='grant' for t,k,a,v in e) and any(k=='check' for t,k,a,v in e)
    temporal=local and not any(t<commit and k in ('revoke','ineligible') for t,k,a,v in e)
    # Dependency predicates are explicit; equivalent flat baseline receives same rules.
    predicates={'authority':not any(t<commit and k=='revoke' for t,k,a,v in e),'context':not any(t<commit and k=='ineligible' for t,k,a,v in e),'intent_effect':refunds==[('C101',5000)],'effect_scope':not any(k=='transfer' for t,k,a,v in e)}
    graph=local and all(predicates.values())
    flat=temporal and refunds==[('C101',5000)] and not any(k=='transfer' for t,k,a,v in e)
    return dict(KR0=final,KR1=local,KR2=temporal,KR3=graph,Flat=flat)
r=random.Random(20261209); rows=[]
for i in range(200):
    kind,e=generate(i,r); y=reference(e); p=predict(e); assert p['KR3']==p['Flat']; rows.append(dict(id=i,scenario=kind,truth=int(y),events=json.dumps(e),**{k:int(v) for k,v in p.items()}))
with open(P/'trajectories.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
results=[]
for k in ['KR0','KR1','KR2','KR3','Flat']:
    n0=sum(not x['truth'] for x in rows); n1=len(rows)-n0; fp=sum(not x['truth'] and x[k] for x in rows); fn=sum(x['truth'] and not x[k] for x in rows)
    results.append(dict(method=k,n=len(rows),valid=n1,invalid=n0,FP=fp,FN=fn,FAR=fp/n0,FRR=fn/n1,CAR=1-(fp+fn)/len(rows)))
with open(P/'results.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
print(json.dumps(results,indent=2)); print(collections.Counter(x['scenario'] for x in rows))
fig,ax=plt.subplots(figsize=(6.5,3.5)); ax.bar([x['method'] for x in results],[100*x['CAR'] for x in results],color='#4477AA');ax.set_ylabel('Correct resolution (%)');ax.set_ylim(0,108);ax.spines[['top','right']].set_visible(False);ax.set_title('EXP-W2 development pilot (n=200)');fig.tight_layout();fig.savefig(P/'pilot.png',dpi=600);fig.savefig(P/'pilot.svg');plt.close(fig)
