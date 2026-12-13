import random,time,csv,statistics,tracemalloc,itertools,platform,sys
from pathlib import Path
import matplotlib.pyplot as plt
P=Path(__file__).parent
methods=['flat_indexed','flat_counter','graph_incremental','graph_counter']
def index(rules,n):
 a=[[] for _ in range(n)]
 for j,r in enumerate(rules):
  for i in r:a[i].append(j)
 return a
class Engine:
 def __init__(self,x,groups,roots,method):
  self.x=x.copy();self.graph=method.startswith('graph');self.counter=method.endswith('counter');self.work=0
  self.layers=[groups,roots] if self.graph else [[tuple(sorted(set(itertools.chain.from_iterable(groups[g] for g in r)))) for r in roots]]
  self.indices=[];self.values=[self.x];self.counts=[]
  for rules in self.layers:
   v=self.values[-1];self.indices.append(index(rules,len(v)));self.values.append([min(v[i] for i in r) for r in rules]);self.counts.append([[sum(v[i]==k for i in r) for k in (0,1)] for r in rules] if self.counter else None)
 def update(self,updates):
  changes=[(i,self.x[i],v) for i,v in updates if self.x[i]!=v]
  for i,o,v in changes:self.x[i]=v
  for l,rules in enumerate(self.layers):
   affected=set();idx=self.indices[l];out=self.values[l+1];inp=self.values[l];counts=self.counts[l]
   for i,o,v in changes:
    for j in idx[i]:
     affected.add(j)
     if self.counter:
      if o<2:counts[j][o]-=1
      if v<2:counts[j][v]+=1
      self.work+=1
   changes=[]
   for j in affected:
    if self.counter: z=0 if counts[j][0] else 1 if counts[j][1] else 2
    else:z=min(inp[i] for i in rules[j]);self.work+=len(rules[j])
    if z!=out[j]:changes.append((j,out[j],z));out[j]=z
  return tuple(self.values[-1])
