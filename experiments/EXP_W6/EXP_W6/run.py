import itertools as it,csv
from pathlib import Path
import matplotlib.pyplot as plt
p=Path(__file__).parent
# intended effect, prohibited effect, restoration, compensation, residual harm
worlds=list(it.product((0,1),repeat=5))
def prop(w):
 y,h,r,c,d=w
 return bool(y and not d and (not h or r))
def resolve(o):
 v={prop(w) for w in worlds if all(a is None or a==b for a,b in zip(o,w))}
 return int(next(iter(v))) if len(v)==1 else -1
def flat(o):
 y,h,r,c,d=o
 if y==0 or d==1 or (h==1 and r==0):return 0
 if y==1 and d==0 and (h==0 or r==1):return 1
 return -1
rows=[]
for o in it.product((None,0,1),repeat=5):
 assert resolve(o)==flat(o)
for w in worlds:
 for mask in it.product((0,1),repeat=5):
  o=tuple(v if m else None for v,m in zip(w,mask)); z=resolve(o)
  assert z==-1 or z==prop(w)
  rows.append([*w,''.join(map(str,mask)),sum(mask),int(prop(w)),z])
with (p/'cases.csv').open('w') as f:
 a=csv.writer(f);a.writerow(['intended','prohibited','restored','compensated','residual','mask','observed','truth','resolution']);a.writerows(rows)
results=[]
for k in range(6):
 s=[r for r in rows if r[6]==k]; n=sum(r[-1]!=-1 for r in s);results.append([k,len(s),n,len(s)-n,100*n/len(s)])
with (p/'results.csv').open('w') as f:
 a=csv.writer(f);a.writerow(['observed','cases','resolved','unresolved','percent_resolved']);a.writerows(results)
print(results)
for name,fn in [('Outcome only',lambda w:w[0]),('Outcome or compensation',lambda w:w[0] and (not w[1] or w[3])),('Restoration without residual check',lambda w:w[0] and (not w[1] or w[2])),('Complete policy',prop)]:
 print(name,sum(bool(fn(w)) and not prop(w) for w in worlds),sum(not fn(w) and prop(w) for w in worlds))
fig,ax=plt.subplots(figsize=(6,3.6));ax.plot(range(6),[r[-1] for r in results],marker='o',color='#4477AA',label='Resolved');ax.plot(range(6),[100-r[-1] for r in results],marker='s',color='#CC6677',label='Unresolved');ax.set(xlabel='Observed predicates',ylabel='Cases (%)',ylim=(0,105),xticks=range(6));ax.legend(frameon=False);fig.tight_layout();fig.savefig(p/'recovery.png',dpi=600);fig.savefig(p/'recovery.svg')
