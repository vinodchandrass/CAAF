"""Reference evaluator for finite Boolean CNF constraints. Python standard library only."""
from itertools import product
import json

def sat(clauses):
    clauses = tuple(frozenset(c) for c in clauses)
    def solve(cs):
        if not cs: return True
        if any(not c for c in cs): return False
        unit = next((next(iter(c)) for c in cs if len(c)==1), None)
        lit = unit if unit is not None else min(min(cs,key=len),key=lambda x:(abs(x),x))
        def assign(v): return tuple(c-{-v} for c in cs if v not in c)
        return solve(assign(lit)) or (unit is None and solve(assign(-lit)))
    return solve(clauses)

def verdict(F, p):
    """p is a signed literal representing the property (use definitional CNF for compound properties)."""
    yes, no = sat([*F,[p]]), sat([*F,[-p]])
    return {(True,False):'supported',(False,True):'refuted',(True,True):'unresolved',(False,False):'inconsistent'}[yes,no]

def encode_truth_table(n, fn):
    p=n+1
    return [[(-i if v else i) for i,v in enumerate(w,1)]+[p if fn(w) else -p] for w in product((False,True),repeat=n)]

def verify():
    cases=[('conjunction',8,lambda w:all(w)),('alternative_authority',7,lambda w:w[0] and (all(w[1:4]) or all(w[4:7]))),('recovery',5,lambda w:w[0] and not w[1] and (not w[2] or w[3]))]
    report=[]
    for name,n,fn in cases:
        cnf=encode_truth_table(n,fn); worlds=list(product((False,True),repeat=n)); counts={k:0 for k in ('supported','refuted','unresolved','inconsistent')}
        for obs in product((-1,0,1),repeat=n):
            vals={fn(w) for w in worlds if all(o==0 or (o==1)==v for o,v in zip(obs,w))}
            expected='supported' if vals=={True} else 'refuted' if vals=={False} else 'unresolved'
            actual=verdict(cnf+[[i*o] for i,o in enumerate(obs,1) if o],n+1)
            assert actual==expected,(name,obs,actual,expected)
            counts[actual]+=1
        assert verdict(cnf+[[1],[-1]],n+1)=='inconsistent'
        counts['inconsistent']+=1
        report.append(dict(model=name,variables=n,checks=sum(counts.values()),disagreements=0,verdict_counts=counts))
    return report
if __name__=='__main__': print(json.dumps(verify(),indent=2))
