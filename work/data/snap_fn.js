// Seat snapshot v2 for Yunnan trip trains, travel dates 10-23 Dec 2026.
// Run in a 12306 tab (any kyfw.12306.cn page; separate from the booking tab). queryG needs no login.
// Result: {t, F:[...], S:[...], errs:[...]}  F = first class, S = second class, in fixed order:
//   routes KMMLHM(C86,C454) LHMEUM(C441,C989,C985,C987) EUMLHM(C88,C442,C374,C988) LHMKMM(C396,C644,C640,C456),
//   each route: dates 10..23 Dec, each date: its trains in the listed order.
// Cell values: Y = available (text), N = none, number = seats left, - = empty, NA = train not listed,
//   ERR = request failed, trailing x = not on sale yet. Several entries for one train code are joined with '/'.
window.__snapFn2=async()=>{
const R=[['KMM','LHM',['C86','C454']],['LHM','EUM',['C441','C989','C985','C987']],['EUM','LHM',['C88','C442','C374','C988']],['LHM','KMM',['C396','C644','C640','C456']]];
const F=[],S=[],errs=[];const sl=ms=>new Promise(r=>setTimeout(r,ms));
const v=z=>z===''?'-':(z==='有'?'Y':(z==='无'?'N':z));
for(const [a,b,tr] of R){for(let d=10;d<=23;d++){const dt='2026-12-'+String(d).padStart(2,'0');
 let rs=null;
 for(let k=0;k<2&&!rs;k++){try{const x=await fetch('/otn/leftTicket/queryG?leftTicketDTO.train_date='+dt+'&leftTicketDTO.from_station='+a+'&leftTicketDTO.to_station='+b+'&purpose_codes=ADULT',{credentials:'include'});const j=await x.json();rs=(j.data&&j.data.result)||null}catch(e){await sl(800)}}
 if(!rs)errs.push(a+b+dt.slice(8));
 for(const t of tr){const oc=(rs||[]).map(s=>s.split('|')).filter(f=>f[3]===t);
  F.push(rs?(oc.length?oc.map(f=>v(f[31])+(f[11]==='Y'?'':'x')).join('/'):'NA'):'ERR');
  S.push(rs?(oc.length?oc.map(f=>v(f[30])).join('/'):'NA'):'ERR')}
 await sl(600)}}
return {t:new Date().toISOString(),F,S,errs}};
