import json,itertools,sys
from pathlib import Path
P=Path(__file__).parent

def evaluate(contract, records):
    atoms=contract['atoms']; admitted=[]; rejected=[]
    for r in records:
        if (r.get('transaction')==contract['transaction'] and r.get('atom') in atoms and type(r.get('value')) is bool and r.get('source')==atoms[r['atom']]['source'] and r.get('boundary')==atoms[r['atom']]['boundary']): admitted.append(r)
        else: rejected.append(r)
    worlds=[dict(zip(atoms,b)) for b in itertools.product((False,True),repeat=len(atoms)) if all(dict(zip(atoms,b))[r['atom']]==r['value'] for r in admitted)]
    def expr(e,w):
        if isinstance(e,str): return w[e]
        op,args=next(iter(e.items()))
        if op=='not': return not expr(args,w)
        if op=='all': return all(expr(a,w) for a in args)
        if op=='any': return any(expr(a,w) for a in args)
        raise ValueError(op)
    def verdict(e):
        v={expr(e,w) for w in worlds}; return {frozenset():'inconsistent',frozenset({True}):'supported',frozenset({False}):'refuted',frozenset({True,False}):'unresolved'}[frozenset(v)]
    return {'feasible_worlds':len(worlds),'properties':{k:verdict(v) for k,v in contract['properties'].items()},'global':verdict({'all':list(contract['properties'].values())}),'rejected_records':len(rejected)}
if __name__=='__main__':
    c=json.loads((P/'contract.json').read_text()); cases=json.loads((P/'cases.json').read_text()); results=[]
    for case in cases:
        r=evaluate(c,case['records']); assert r['global']==case['expected'],(case['id'],r); results.append({'id':case['id'],**r})
    print(json.dumps(results,indent=2)); (P/'results.json').write_text(json.dumps(results,indent=2)+'\n')
