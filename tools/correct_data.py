"""Apply a documented, single-field historical JSON correction. Dry run by default."""
import argparse, json, hashlib, datetime, os, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def atomic(p, data):
    fd,tmp=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('path'); a.add_argument('array',choices=['votes','profiles','referendum','party_list','seats','shared','members','aliases']); a.add_argument('index',type=int); a.add_argument('field'); a.add_argument('--old',required=True,type=json.loads); a.add_argument('--new',required=True,type=json.loads); a.add_argument('--reason',required=True); a.add_argument('--source',required=True); a.add_argument('--apply',action='store_true'); x=a.parse_args()
    p=(ROOT/x.path).resolve(); rel=p.relative_to(ROOT).as_posix()
    if not p.is_relative_to(ROOT/'data') or len(Path(rel).parts)!=4 or p.suffix!='.json': a.error('Only historical election JSON files are supported')
    if x.index<0 or not x.reason.strip() or not x.source.strip(): a.error('Invalid index or missing evidence')
    original=p.read_bytes(); d=json.loads(original); row=d[x.array][x.index]; old=row[x.field]
    if type(old)!=type(x.old) or old!=x.old: a.error(f'Current value differs: {old!r}')
    if type(old)!=type(x.new) or isinstance(old,(dict,list)): a.error('Only scalar changes of the same type are supported')
    if x.field in {'geo','station','race','number','group_id','file','line','key','election','old_id'}: a.error('Identity fields require manual structural review')
    if x.field in {'votes','valid','invalid','total','eligible','agree','disagree','seats'} and (type(x.new)!=int or x.new<0): a.error('Vote/seat counts must be nonnegative integers')
    if old==x.new: a.error('No change')
    event=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),path=rel,array=x.array,index=x.index,field=x.field,old=old,new=x.new,reason=x.reason,source=x.source,locator=row.get('geo'),before_sha256=hashlib.sha256(original).hexdigest())
    print(json.dumps(event,ensure_ascii=False,indent=2))
    if not x.apply: print('Preview only; add --apply to write.');return
    log=ROOT/'quality'/'corrections.json'; history=json.loads(log.read_text(encoding='utf8')) if log.exists() else []
    row[x.field]=x.new; updated=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode(); event['after_sha256']=hashlib.sha256(updated).hexdigest(); history.append(event)
    atomic(p,updated)
    try: atomic(log,json.dumps(history,ensure_ascii=False,indent=2).encode())
    except Exception: atomic(p,original);raise
    print('Saved. Run python tools/audit_data.py and review related totals and source flags.')
if __name__=='__main__':main()
