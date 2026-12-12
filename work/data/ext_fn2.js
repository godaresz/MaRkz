// Extended tracker: travel days 24-31 Dec 2026 (first class only), follows each day's sale opening.
// Rows go to window.__extRows [{t,d,m,F}] (m: 's' slow full pass, 'f' fast opening-day pass). F = 14 cells,
// order KMMLHM(C86,C454) LHMEUM(C441,C989,C985,C987) EUMLHM(C88,C442,C374,C988) LHMKMM(C396,C644,C640,C456).
// Values: Y, N, number, - ; NA = train not listed (not on sale yet); ERR = request failed; trailing x = not on sale.
// Slow pass: every ~5 min, all days 24..31. Fast pass: random 30-60 s, only the day that opens today (Thai date + 14),
// between 12:30 and 16:30 Thai. Paused in the same real-booking windows as the main watcher.
(()=>{
if(window.__extTimer){clearTimeout(window.__extTimer)}
if(window.__extSlow){clearInterval(window.__extSlow)}
window.__extRows=window.__extRows||[];
const R=[['KMM','LHM',['C86','C454']],['LHM','EUM',['C441','C989','C985','C987']],['EUM','LHM',['C88','C442','C374','C988']],['LHM','KMM',['C396','C644','C640','C456']]];
const sl=ms=>new Promise(r=>setTimeout(r,ms));
const v=z=>z===''?'-':(z==='有'?'Y':(z==='无'?'N':z));
const thai=()=>new Date(Date.now()+7*3600e3);
const paused=()=>{const t=thai();const d=t.getUTCDate(),m=t.getUTCHours()*60+t.getUTCMinutes();
 return (d===11&&((m>=13*60+55&&m<=14*60+5)||(m>=15*60+10&&m<=15*60+20)))||(d===10&&(m>=15*60&&m<=15*60+50))||(d===12&&((m>=13*60+25&&m<=13*60+35)))||(d===15&&((m>=13*60+55&&m<=14*60+5)||(m>=15*60+10&&m<=15*60+20)))||(d===16&&m>=15*60+10&&m<=15*60+20)};
const one=async(d)=>{const dt='2026-12-'+String(d).padStart(2,'0');const F=[];
 for(const [a,b,tr] of R){let rs=null;
  for(let k=0;k<2&&!rs;k++){try{const x=await fetch('/otn/leftTicket/queryG?leftTicketDTO.train_date='+dt+'&leftTicketDTO.from_station='+a+'&leftTicketDTO.to_station='+b+'&purpose_codes=ADULT',{credentials:'include'});const j=await x.json();rs=(j.data&&j.data.result)||null}catch(e){await sl(800)}}
  for(const t of tr){const oc=(rs||[]).map(s=>s.split('|')).filter(f=>f[3]===t);
   F.push(rs?(oc.length?oc.map(f=>v(f[31])+(f[11]==='Y'?'':'x')).join('/'):'NA'):'ERR')}
  await sl(400)}
 return F};
const push=(d,m,F)=>{window.__extRows.push({t:new Date().toISOString(),d,m,F});try{sessionStorage.setItem('EXT_ROWS',JSON.stringify(window.__extRows))}catch(e){}};
let busy=false;
const slow=async()=>{if(busy||paused())return;busy=true;try{for(let d=24;d<=31;d++){push(d,'s',await one(d))}}catch(e){}finally{busy=false}};
const fast=async()=>{const t=thai();const m=t.getUTCHours()*60+t.getUTCMinutes();
 try{if(!busy&&!paused()&&m>=12*60+30&&m<=16*60+30){const od=t.getUTCMonth()===11?t.getUTCDate()+14:0;
   if(od>=24&&od<=31){busy=true;try{push(od,'f',await one(od))}finally{busy=false}}}}catch(e){busy=false}
 window.__extTimer=setTimeout(fast,30000+Math.random()*30000)};
window.__extSlow=setInterval(slow,5*60e3);
slow();window.__extTimer=setTimeout(fast,45000);
})();
