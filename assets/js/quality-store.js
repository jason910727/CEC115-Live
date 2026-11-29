/* Single source of truth for quality records. */
window.QualityStore=(()=>{
 const active=x=>!['corrected','verified','duplicate'].includes(x.status);
 let promise;
 const load=()=>promise??=(async()=>{const r=await fetch('quality/issues.json',{cache:'no-cache'});if(!r.ok)throw Error('品質資料 '+r.status);const a=await r.json();if(!Array.isArray(a))throw Error('品質資料格式錯誤');return a;})();
 const year=(a,y)=>a.filter(x=>active(x)&&String(x.year??'unknown')===String(y??'unknown'));
 const election=(a,e)=>a.filter(x=>active(x)&&x.election_id===e.id);
 const file=(a,e,f)=>election(a,e).filter(x=>[x.path,x.target].includes('data/'+e.folder+'/'+f.file));
 const geo=(a,e,f,g)=>file(a,e,f).filter(x=>{const t=x.geo;if(!t)return false;const parts=g.id.split('/'),other=t.split('/');let end=parts.length;while(end>2&&/^0+$/.test(parts[end-1]))end--;return parts.slice(0,end).every((p,i)=>p===other[i]);});
 return {load,active,year,election,file,geo};
})();
