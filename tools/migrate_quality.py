"""One-time V7.1 migration. Run from a backed-up repository before deploying V7.2."""
from pathlib import Path
import json, hashlib, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(p.read_text(encoding='utf-8'))
def write(p,x): p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
def main():
 q=ROOT/'quality/issues.json'; old=read(q)
 if old and all('id' in x and 'status' in x for x in old): raise SystemExit('Already migrated; no changes.')
 catalog=read(ROOT/'data/catalog.json'); folders={}; entries=[]
 for y in catalog:
  p=ROOT/'data'/y['index']; es=read(p); entries.append((p,es))
  for e in es: folders['data/'+e['folder']]=e
 # Refresh legacy scan before removing the original issue arrays. Candidate output only.
 subprocess.run([sys.executable,str(ROOT/'tools/audit_data.py'),'--output',str(ROOT/'quality/audit-candidates.json')],check=True)
 rows=read(ROOT/'quality/audit-candidates.json'); seen={}
 for x in rows:
  path=x.get('target') or x['path']; folder=path.rsplit('/',1)[0]; e=folders.get(folder)
  if not e: e=folders.get(x['path'].rsplit('/',1)[0])
  if e:
   x['election_id']=e['id']; x['year']=e['year'] or 'unknown'; x['title']=e['title']
   geos={g['id'] for f in e['files'] for g in f['geos']}; x['geo']=x.get('locator') if x.get('locator') in geos else None
   if x['kind']=='既有疑義':
    raw=read(ROOT/x['path'])['issues'][x['record']]; x['legacy']=raw
  else: x['election_id']=None; x['geo']=None
  key=json.dumps(x,ensure_ascii=False,sort_keys=True); base='Q-'+hashlib.sha256(key.encode()).hexdigest()[:20]; n=seen.get(base,0);seen[base]=n+1
  x.update(id=base if not n else f'{base}-{n}',status='pending',resolution='',resolved_at=None)
 # Write the complete central records before deleting redundant fields.
 q.write_text("[\n"+",\n".join(json.dumps(x,ensure_ascii=False,separators=(",",":")) for x in rows)+"\n]\n",encoding="utf-8")
 for p,es in entries:
  for e in es:
   e.pop('flags',None)
   for f in e['files']:
    f.pop('flags',None)
    for g in f['geos']: g.pop('flags',None);g.pop('direct',None)
   ep=ROOT/'data'/e['folder']/'extra.json'
   if ep.exists():
    d=read(ep);d.pop('issues',None);write(ep,d)
  write(p,es)
 for y in catalog:y.pop('flags',None)
 write(ROOT/'data/catalog.json',catalog)
 for name in ['summary.json','issues.csv','audit-candidates.json']:(ROOT/'quality'/name).unlink(missing_ok=True)
 print('Migrated',len(rows),'records; original vote files unchanged.')
if __name__=='__main__':main()
