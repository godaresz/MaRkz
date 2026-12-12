// Keep-alive v2 for the 12306 login (watcher tab). Never enters credentials.
// Every tick: checkUser. Every ~4-7 min (and right away if checkUser fails): token renewal = uamtk -> uamauthclient
// (the same silent renewal the 12306 pages do, uses the existing session cookie). Random gaps 20 s - 2.5 min.
// Marks window.__kaLost only if checkUser still fails after a renewal attempt.
(()=>{
if(window.__kaTimer){clearTimeout(window.__kaTimer)}
window.__kaLog=window.__kaLog||[];window.__kaLost=null;window.__kaCount=window.__kaCount||0;window.__kaRenew=window.__kaRenew||0;
const rnd=(a,b)=>a+Math.random()*(b-a);
const H={'Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'};
const post=(u,b)=>fetch(u,{method:'POST',credentials:'include',headers:H,body:b});
const log=(o)=>{window.__kaLog.push(Object.assign({t:new Date().toISOString()},o));if(window.__kaLog.length>80)window.__kaLog.shift()};
const check=async()=>{const r=await post('/otn/login/checkUser','_json_att=');const j=await r.json();return !!(j.data&&j.data.flag)};
const renew=async()=>{const r=await post('/passport/web/auth/uamtk','appid=otn');const j=await r.json();
 if(j.result_code!==0||!j.newapptk){log({k:'renew',ok:false,rc:j.result_code});return false}
 const r2=await post('/otn/uamauthclient','tk='+encodeURIComponent(j.newapptk));const j2=await r2.json();
 const ok=j2.result_code===0;log({k:'renew',ok,rc:j2.result_code});if(ok)window.__kaRenew++;return ok};
let nextRenew=Date.now()+rnd(3,6)*60e3;
const tick=async()=>{
 try{
  let ok=await check();log({k:'check',ok});window.__kaCount++;
  if(!ok){try{await renew()}catch(e){log({k:'err',m:String(e).slice(0,60)})}ok=await check();log({k:'recheck',ok});
   if(!ok){window.__kaLost=new Date().toISOString()}else{window.__kaLost=null}nextRenew=Date.now()+rnd(4,7)*60e3}
  else if(Date.now()>=nextRenew){try{await renew()}catch(e){log({k:'err',m:String(e).slice(0,60)})}nextRenew=Date.now()+rnd(4,7)*60e3}
 }catch(e){log({k:'err',m:String(e).slice(0,60)})}
 const gap=Math.max(20e3,Math.min(150e3,Math.exp(Math.log(20e3)+Math.random()*(Math.log(150e3)-Math.log(20e3)))+rnd(-3,3)*1000));
 window.__kaNext=new Date(Date.now()+gap).toISOString();
 window.__kaTimer=setTimeout(tick,gap);
};
window.__kaTimer=setTimeout(tick,rnd(3,10)*1000);
})();
