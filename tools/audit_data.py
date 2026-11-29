from pathlib import Path
import json,csv,collections,re
ROOT=Path(__file__).resolve().parents[1]
def main():
 def load(p):return json.loads(p.read_text(encoding='utf-8'))
 issues=[]; counts=collections.Counter(); files=0; rows=collections.Counter(); indexed=set(); categories=collections.Counter()
 def add(kind,p,category,detail='',**kw):
  issues.append(dict(kind=kind,path=p.relative_to(ROOT).as_posix(),category=category,detail=detail,**kw)); categories[category]+=1
 catalog=load(ROOT/'data/catalog.json')
 for y in catalog:
  idx=ROOT/'data'/y['index']; es=load(idx)
  if len(es)!=y['count']:add('結構錯誤',idx,'catalog_count','年度筆數不符')
  for e in es:
   folder=ROOT/'data'/e['folder']; extra=folder/'extra.json'; indexed.add(extra)
   geo_paths={g['id']:folder/f['file'] for f in e['files'] for g in f['geos']}
   if y['year'] is None:add('待查證',idx,'unknown_year','年份未確認',year='unknown',title=e['title'],target=extra.relative_to(ROOT).as_posix())
   if extra.exists():
    for i,x in enumerate(load(extra).get('issues',[])):
     target=geo_paths.get(x.get('locator')); add('既有疑義',extra,x.get('category','unknown'),x.get('reason',''),year=y['year'] or 'unknown',title=e['title'],locator=x.get('locator',''),source=x.get('file',''),record=i,target=target.relative_to(ROOT).as_posix() if target else '',current=x.get('current_raw',''),alternative=x.get('alternative_raw',''))
   else:add('結構錯誤',extra,'missing_file','缺少補充資料')
   for f in e['files']:
    p=folder/f['file']; indexed.add(p)
    if not p.exists():add('結構錯誤',p,'missing_file','索引指向不存在檔案');continue
    try:d=load(p)
    except Exception as ex:add('結構錯誤',p,'invalid_json',str(ex));continue
    files+=1; geos={g['id'] for g in f['geos']}; actual=set()
    for k in ('votes','profiles','referendum'):
     if not isinstance(d.get(k),list):add('結構錯誤',p,'invalid_schema',k);continue
     rows[k]+=len(d[k]); seen=set()
     for i,r in enumerate(d[k]):
      g=r.get('geo'); actual.add(g); key=(g,r.get('station'),r.get('race'),r.get('number'))
      if key in seen:add('待查證',p,'duplicate_key',k,year=y['year'] or 'unknown',title=e['title'],locator=str(key),record=i)
      seen.add(key)
      for field in ('votes','valid','invalid','total','eligible','agree','disagree'):
       v=r.get(field)
       if v is not None and (not isinstance(v,int) or v<0):add('待查證',p,'invalid_count',f'{k}.{field}={v}',year=y['year'] or 'unknown',title=e['title'],locator=g,record=i)
      if k=='profiles' and all(isinstance(r.get(a),int) for a in ('valid','invalid','total')) and r['valid']+r['invalid']!=r['total']:add('待查證',p,'profile_arithmetic','有效+無效≠投票數',year=y['year'] or 'unknown',title=e['title'],locator=g,record=i,current=r)
    if actual-geos:add('結構錯誤',p,'unindexed_geo',str(sorted(actual-geos,key=str)))
 for p in (ROOT/'data').glob('*/*/*.json'):
  if p not in indexed:add('待查證',p,'orphan_json','未被年度索引引用')
 current=ROOT/'current/2026'; a=load(current/'audit.json')
 for i,x in enumerate(a['unmatched']):add('待查證',current/'audit.json','2026_unmatched','清冊與封存結果未匹配',year=2026,title=x[4],locator=x[1],record=i,current=x,target='current/2026/results.json')
 result=load(current/'results.json')
 for url,r in result.items():
  vs=r.get('votes',[]); total=sum(x[1]['votes'] for x in vs); keys=set()
  for key,v in vs:
   if key in keys:add('待查證',current/'results.json','2026_duplicate',key,year=2026,locator=url)
   keys.add(key)
   if v['votes']<0 or (total and abs(v['rate']-100*v['votes']/total)>.011):add('待查證',current/'results.json','2026_rate_or_count',key,year=2026,locator=url,current=v)
 # parse every remaining JSON including maps and metadata
 json_count=0
 for p in ROOT.rglob('*.json'):
  if 'quality' in p.parts:continue
  json_count+=1
  if p in indexed:continue
  try:load(p)
  except Exception as ex:add('結構錯誤',p,'invalid_json',str(ex))
 out=ROOT/'quality';out.mkdir(exist_ok=True)
 summary=dict(json_files=json_count,history_files=files,elections=sum(y['count'] for y in catalog),rows=dict(rows),categories=dict(categories),kinds=dict(collections.Counter(x['kind'] for x in issues)),current_groups=len(result),issues=len(issues))
 (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');(out/'issues.json').write_text(json.dumps(issues,ensure_ascii=False,separators=(',',':')),encoding='utf8')
 with (out/'issues.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['kind','year','title','category','path','target','locator','record','source','detail','current','alternative']);w.writeheader();w.writerows(issues)
 print(summary)
if __name__=='__main__':main()
