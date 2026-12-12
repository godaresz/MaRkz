// Side tracker: C452 (LHM->KMM 08:08-12:02), first class, travel days 10..31 Dec 2026. Rows -> window.__c452Rows [{t,V[22]}].
(()=>{
if(window.__c452Timer){clearInterval(window.__c452Timer)}
window.__c452Rows=window.__c452Rows||[];
const sl=ms=>new Promise(r=>setTimeout(r,ms));
const v=z=>z===''?'-':(z==='有'?'Y':(z==='无'?'N':z));
const thai=()=>new Date(Date.now()+7*3600e3);
const paused=()=>{const t=thai();const d=t.getUTCDate(),m=t.getUTCHours()*60+t.getUTCMinutes();
 return (d===11&&((m>=13*60+55&&m<=14*60+5)||(m>=15*60+10&&m<=15*60+20)))||(d===12&&((m>=13*60+25&&m<=13*60+35)))||(d===15&&((m>=13*60+55&&m<=14*60+5)||(m>=15*60+10&&m<=15*60+20)))||(d===16&&m>=15*60+10&&m<=15*60+20)};
let busy=false;
const run=async()=>{if(busy||paused())return;busy=true;try{const V=[];
 for(let d=10;d<=31;d++){const dt='2026-12-'+String(d).padStart(2,'0');let rs=null;
  for(let k=0;k<2&&!rs;k++){try{const x=await fetch('/otn/leftTicket/queryG?leftTicketDTO.train_date='+dt+'&leftTicketDTO.from_station=LHM&leftTicketDTO.to_station=KMM&purpose_codes=ADULT',{credentials:'include'});const j=await x.json();rs=(j.data&&j.data.result)||null}catch(e){await sl(800)}}
  const oc=(rs||[]).map(s=>s.split('|')).filter(f=>f[3]==='C452');
  V.push(rs?(oc.length?oc.map(f=>v(f[31])+(f[11]==='Y'?'':'x')).join('/'):'NA'):'ERR');
  await sl(350)}
 window.__c452Rows.push({t:new Date().toISOString(),V});try{sessionStorage.setItem('C452_ROWS',JSON.stringify(window.__c452Rows))}catch(e){}
}catch(e){}finally{busy=false}};
window.__c452Timer=setInterval(run,5*60e3);run();
})();
