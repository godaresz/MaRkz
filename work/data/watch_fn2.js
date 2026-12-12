// Ticket-increase watcher (first class only). Run once in the snapshot tab (needs window.__snapFn2 from snap_fn.js).
// Every 5 minutes it takes a snapshot, compares first class with the previous one and pushes events
// {t, route, day, train, from, to, up} into window.__watchEvents (also sessionStorage WATCH_EVENTS).
// Paused during real booking windows (Thai time): 12 Dec 13:15-14:00, 15 Dec 13:50-15:35, 16 Dec 15:00-15:35.
(()=>{
if(window.__watchTimer){clearInterval(window.__watchTimer)}
const R=[['KMMLHM',['C86','C454']],['LHMEUM',['C441','C989','C985','C987']],['EUMLHM',['C88','C442','C374','C988']],['LHMKMM',['C396','C644','C640','C456']]];
const labels=[];for(const [rk,tr] of R)for(let d=10;d<=23;d++)for(const t of tr)labels.push([rk,d,t]);
const score=v=>{if(v===''||v==='ERR'||v==='NA')return null;let b=null;for(let p of v.split('/')){p=p.replace(/x$/,'');let s;if(p==='N'||p==='-')s=0;else if(p==='Y')s=1000;else if(/^\d+$/.test(p))s=+p;else continue;b=b===null?s:Math.max(b,s)}return b};
window.__watchEvents=window.__watchEvents||[];
window.__watchState={busy:false,last:null,runs:0,lastRun:null,errs:0};
const paused=()=>{const t=new Date(Date.now()+7*3600e3);const d=t.getUTCDate(),m=t.getUTCHours()*60+t.getUTCMinutes();
 return (d===10&&(m>=15*60&&m<=15*60+50))||(d===12&&((m>=13*60+25&&m<=13*60+35)))||(d===15&&((m>=13*60+55&&m<=14*60+5)||(m>=15*60+10&&m<=15*60+20)))||(d===16&&m>=15*60+10&&m<=15*60+20)};
const run=async()=>{const S=window.__watchState;if(S.busy||paused()||!window.__snapFn2)return;S.busy=true;
 try{const r=await window.__snapFn2();S.runs++;S.lastRun=r.t;if(r.errs.length>8){S.errs++;return}
  if(S.last){for(let i=0;i<labels.length;i++){const a=score(S.last[i]),b=score(r.F[i]);if(a!==null&&b!==null&&a!==b){
    window.__watchEvents.push({t:r.t,route:labels[i][0],day:labels[i][1],train:labels[i][2],from:S.last[i],to:r.F[i],up:b>a?1:0})}}}
  S.last=r.F;S.lastS=r.S;
  try{sessionStorage.setItem('WATCH_EVENTS',JSON.stringify(window.__watchEvents))}catch(e){}
 }catch(e){S.errs++}finally{S.busy=false}};
window.__watchTimer=setInterval(run,5*60e3);run();
})();
