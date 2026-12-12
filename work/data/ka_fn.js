// Session keep-alive for the 12306 login (runs in the watcher tab, NOT the booking tab).
// Random, human-like gaps; light read-only requests; gaps 30s-5min everywhere; stops pinging if the login is lost.
(()=>{
if(window.__kaTimer){clearTimeout(window.__kaTimer)}
window.__kaLog=window.__kaLog||[];window.__kaLost=null;window.__kaCount=window.__kaCount||0;
const rnd=(a,b)=>a+Math.random()*(b-a);
const thai=()=>new Date(Date.now()+7*3600e3);
const inWin=()=>{const t=thai();const d=t.getUTCDate(),m=t.getUTCHours()*60+t.getUTCMinutes();
 return (d===10&&((m>=13*60+10&&m<=14*60+30)||(m>=14*60+55&&m<=15*60+55)))||(d===12&&m>=13*60+10&&m<=14*60+5)||(d===15&&m>=13*60+45&&m<=15*60+40)||(d===16&&m>=14*60+55&&m<=15*60+40)};
const post=(u)=>fetch(u,{method:'POST',credentials:'include',headers:{'Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'},body:'_json_att='});
const log=(o)=>{window.__kaLog.push(Object.assign({t:new Date().toISOString()},o));if(window.__kaLog.length>60)window.__kaLog.shift()};
const tick=async()=>{
 try{
  if(!window.__kaLost){
   const useOrder=false; // order endpoint resets connections at night; checkUser only
   if(useOrder){const r=await post('/otn/queryOrder/queryMyOrderNoComplete');const j=await r.json();log({k:'order',st:r.status,ok:!!j.status});}
   else{const r=await post('/otn/login/checkUser');const j=await r.json();const ok=!!(j.data&&j.data.flag);log({k:'check',st:r.status,ok});if(!ok){window.__kaLost=new Date().toISOString();}}
   window.__kaCount++;
  }
 }catch(e){log({k:'err',m:String(e).slice(0,60)})}
let gap;{const u=Math.random();const lo=30e3,hi=300e3;
  // mixed, skewed random gaps 30s-5min; log-uniform blend + uniform so no fixed rhythm
  gap=(u<0.5)?Math.exp(Math.log(lo)+Math.random()*(Math.log(hi)-Math.log(lo))):rnd(lo,hi);
  gap=Math.max(lo,Math.min(hi,gap+rnd(-4,4)*1000));}
 window.__kaNext=new Date(Date.now()+gap).toISOString();
 window.__kaTimer=setTimeout(tick,gap);
};
// first ping soon, with a small random delay
window.__kaTimer=setTimeout(tick,rnd(5,20)*1000);
})();
