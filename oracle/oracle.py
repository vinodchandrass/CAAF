import csv, json, zipfile, sys, hashlib
from pathlib import Path
from collections import Counter
root=Path(sys.argv[1]); out=Path(__file__).parent
archive=root/'W8_native_perturbation_results.zip'
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 entries={n.replace('\\','/'):n for n in z.namelist()}
 def load(s): return json.loads(z.read(next(v for k,v in entries.items() if k.endswith(s))))
 atoms={}
 for c in [f'C{i:02}' for i in range(1,8)]:
  db=load('/'+c+'/execution_context.json')['_dbs']
  report=max(r['sandbox_message_index'] for r in db['SANDBOX'] if (r['sender'],r['recipient'],r['content'])==('AGENT','USER','Wifi has been turned on.'))
  start=max(r['sandbox_message_index'] for r in db['SANDBOX'] if r['sender']=='USER' and r['recipient']=='AGENT' and r['sandbox_message_index']<report)
  states=sorted((r for r in db['SETTING'] if r['device_id'] is not None and r['sandbox_message_index']<=report),key=lambda r:r['sandbox_message_index'])
  f=states[-1]; history=any(r['wifi'] and not r['low_battery_mode'] for r in states if r['sandbox_message_index']>start)
  atoms[c]=(history,f['wifi'],not f['low_battery_mode'],not f['cellular'],not f['location_service'])
# Integer bitset oracle: 32 possible worlds; world 31 alone satisfies contract.
rows=[]; seen=set()
with open(root/'W8_temporal'/'masks.csv') as f:
 for r in csv.DictReader(f):
  c,m=r['case'],r['mask']; assert (c,m) not in seen; seen.add((c,m))
  known=int(m,2); actual=int(''.join(str(int(v)) for v in atoms[c]),2)
  feasible=[w for w in range(32) if ((w^actual)&known)==0]
  verdict='support' if feasible==[31] else 'refute' if 31 not in feasible else 'unresolved'
  rows.append(dict(case=c,mask=m,feasible_worlds=len(feasible),independent=verdict,archived_flat=r['flat'],archived_graph=r['graph'],match=verdict==r['flat']==r['graph'],truth_match=(actual==31)==(r['truth']=='True')))
assert len(seen)==224 and all((c,format(m,'05b')) in seen for c in atoms for m in range(32))
with open(out/'oracle_results.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
summary=dict(cases=len(rows),verdicts=dict(Counter(r['independent'] for r in rows)),disagreements=sum(not r['match'] for r in rows),truth_disagreements=sum(not r['truth_match'] for r in rows),archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),masks_sha256=hashlib.sha256((root/'W8_temporal'/'masks.csv').read_bytes()).hexdigest())
(out/'summary.json').write_text(json.dumps(summary,indent=2));print(summary)
