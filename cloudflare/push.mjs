// Reminders for the PC and the phone (Web Push). Reached only after the Worker has verified the owner.
// The page works out when each reminder is due and sends that short list here; once a minute the Worker looks only at the list, never at the whole record.
// The signing key is made here on first use and stays in the owner's own database. Messages are encrypted for each device (RFC 8291), so the push services cannot read them.
import {ICON,BADGE} from "./push-icons.mjs";
const MAX=200000,ITEMS=300,LATE=3*3600000,TTL=14400;
const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
export const SCHEMA=[
 "CREATE TABLE IF NOT EXISTS push_key (id INTEGER PRIMARY KEY CHECK(id=1), pub TEXT NOT NULL, priv TEXT NOT NULL, origin TEXT NOT NULL)",
 "CREATE TABLE IF NOT EXISTS push_device (id TEXT PRIMARY KEY, endpoint TEXT NOT NULL, p256dh TEXT NOT NULL, auth TEXT NOT NULL, name TEXT NOT NULL, created_at INTEGER NOT NULL, ok_at INTEGER)",
 "CREATE TABLE IF NOT EXISTS push_item (id TEXT PRIMARY KEY, at INTEGER NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, open TEXT NOT NULL, sent INTEGER NOT NULL DEFAULT 0)",
 "CREATE INDEX IF NOT EXISTS push_item_due ON push_item(sent,at)",
 "CREATE TABLE IF NOT EXISTS push_rev (id INTEGER PRIMARY KEY CHECK(id=1), rev INTEGER NOT NULL)"
];
let ready=null;
function ensure(env){return ready||=env.DB.batch(SCHEMA.map(q=>env.DB.prepare(q))).catch(e=>{ready=null;throw e})}
const enc=s=>new TextEncoder().encode(s);
const b64=u=>btoa(String.fromCharCode(...new Uint8Array(u))).replace(/\+/g,"-").replace(/\//g,"_").replace(/=+$/,"");
const raw=s=>Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/").padEnd(Math.ceil(s.length/4)*4,"=")),c=>c.charCodeAt(0));
const join=(...a)=>{const out=new Uint8Array(a.reduce((n,x)=>n+x.length,0));let at=0;for(const x of a){out.set(x,at);at+=x.length}return out};
async function hkdf(salt,ikm,info,len){const k=await crypto.subtle.importKey("raw",ikm,"HKDF",false,["deriveBits"]);return new Uint8Array(await crypto.subtle.deriveBits({name:"HKDF",hash:"SHA-256",salt,info},k,len*8))}
// `fixed` is used only by the test that checks the worked example in RFC 8291.
export async function encrypt(device,text,fixed={}){
  const ua=raw(device.p256dh),auth=raw(device.auth),pair=fixed.pair||await crypto.subtle.generateKey({name:"ECDH",namedCurve:"P-256"},true,["deriveBits"]);
  const own=new Uint8Array(await crypto.subtle.exportKey("raw",pair.publicKey)),theirs=await crypto.subtle.importKey("raw",ua,{name:"ECDH",namedCurve:"P-256"},false,[]);
  const secret=new Uint8Array(await crypto.subtle.deriveBits({name:"ECDH",public:theirs},pair.privateKey,256)),salt=fixed.salt||crypto.getRandomValues(new Uint8Array(16));
  const ikm=await hkdf(auth,secret,join(enc("WebPush: info\0"),ua,own),32),cek=await hkdf(salt,ikm,enc("Content-Encoding: aes128gcm\0"),16),nonce=await hkdf(salt,ikm,enc("Content-Encoding: nonce\0"),12);
  const key=await crypto.subtle.importKey("raw",cek,"AES-GCM",false,["encrypt"]),body=new Uint8Array(await crypto.subtle.encrypt({name:"AES-GCM",iv:nonce},key,join(enc(text),new Uint8Array([2]))));
  return join(salt,new Uint8Array([0,0,16,0,own.length]),own,body)
}
async function signing(env,origin=null){
  let row=await env.DB.prepare("SELECT pub,priv,origin FROM push_key WHERE id=1").first();
  if(!row&&origin){
    const pair=await crypto.subtle.generateKey({name:"ECDSA",namedCurve:"P-256"},true,["sign","verify"]),pub=b64(await crypto.subtle.exportKey("raw",pair.publicKey)),priv=JSON.stringify(await crypto.subtle.exportKey("jwk",pair.privateKey));
    await env.DB.prepare("INSERT INTO push_key(id,pub,priv,origin) VALUES(1,?,?,?) ON CONFLICT(id) DO NOTHING").bind(pub,priv,origin).run();
    row=await env.DB.prepare("SELECT pub,priv,origin FROM push_key WHERE id=1").first()
  }
  return row
}
async function permit(key,endpoint){
  const head=b64(enc(JSON.stringify({typ:"JWT",alg:"ES256"}))),claims=b64(enc(JSON.stringify({aud:new URL(endpoint).origin,exp:Math.floor(Date.now()/1000)+43200,sub:key.origin})));
  const jwk=JSON.parse(key.priv),k=await crypto.subtle.importKey("jwk",{kty:jwk.kty,crv:jwk.crv,x:jwk.x,y:jwk.y,d:jwk.d},{name:"ECDSA",namedCurve:"P-256"},false,["sign"]);
  return "vapid t="+head+"."+claims+"."+b64(await crypto.subtle.sign({name:"ECDSA",hash:"SHA-256"},k,enc(head+"."+claims)))+", k="+key.pub
}
// Only the push services of the browsers themselves may be called.
const service=s=>{try{const u=new URL(s);return u.protocol==="https:"&&!u.port&&!u.username&&s.length<1000&&/(^|\.)(fcm\.googleapis\.com|push\.services\.mozilla\.com|notify\.windows\.com|push\.apple\.com)$/.test(u.hostname)}catch{return false}};
async function deliver(env,key,device,message){
  try{
    const r=await fetch(device.endpoint,{method:"POST",redirect:"manual",headers:{Authorization:await permit(key,device.endpoint),"Content-Encoding":"aes128gcm","Content-Type":"application/octet-stream",TTL:String(TTL),Urgency:"high"},body:await encrypt(device,JSON.stringify(message)),signal:AbortSignal.timeout(10000)});
    await r.body?.cancel();
    if(r.ok){await env.DB.prepare("UPDATE push_device SET ok_at=? WHERE id=?").bind(Date.now(),device.id).run();return "ok"}
    if(r.status===404||r.status===410){await env.DB.prepare("DELETE FROM push_device WHERE id=?").bind(device.id).run();return "gone"}
    return "fail"
  }catch{return "fail"}
}
const devices=async env=>(await env.DB.prepare("SELECT id,endpoint,p256dh,auth,name,created_at,ok_at FROM push_device ORDER BY created_at").all()).results;
const listed=a=>a.map(({id,name,created_at,ok_at})=>({id,name,created:created_at,ok:ok_at}));
// A reminder that rings again is kept as rows of their own: "<id>#1/2", "<id>#2/2". All of them belong to the row without "#".
const base=id=>id.replace(/#\d+\/\d+$/,"");
const quiet=(env,id)=>id.startsWith("many:")?env.DB.prepare("UPDATE push_item SET sent=1 WHERE sent=0 AND instr(id,'#')>0 AND at<=?").bind(Date.now()+1800000).run():env.DB.prepare("UPDATE push_item SET sent=1 WHERE sent=0 AND substr(id,1,?)=?").bind(id.length+1,id+"#").run();
// Runs every minute. A reminder is claimed before it is sent, so it can never ring twice.
export async function tick(env,now=Date.now()){
  await ensure(env);
  const all=(await env.DB.prepare("UPDATE push_item SET sent=1 WHERE sent=0 AND at<=? RETURNING id,at,title,body,open").bind(now).all()).results.filter(x=>x.at>now-LATE).sort((a,b)=>a.at-b.at);
  const due=[...new Map(all.map(x=>[base(x.id),x])).values()];if(!due.length)return 0;
  await env.DB.prepare("DELETE FROM push_item WHERE sent=1 AND at<?").bind(now-3*86400000).run();
  const list=await devices(env),key=await signing(env);if(!list.length||!key)return 0;
  const shown=due.length>3?[{id:"many:"+due[0].at,title:"알림 "+due.length+"개",body:due.slice(0,6).map(x=>x.title).join(", ")+(due.length>6?" 외":""),open:"list",left:1}]:due;
  for(const x of shown){
    x.left??=(await env.DB.prepare("SELECT COUNT(*) AS n FROM push_item WHERE sent=0 AND substr(id,1,?)=?").bind(base(x.id).length+1,base(x.id)+"#").first()).n;
    const got=await Promise.all(list.map(d=>deliver(env,key,d,{id:base(x.id),title:x.title,body:x.body,open:x.open,left:x.left})));
    // Nothing got through and it is still fresh: the next minute tries again.
    if(got.every(r=>r==="fail")){const again=x.id.startsWith("many:")?due:[x];for(const y of again)if(y.at>now-600000)await env.DB.prepare("UPDATE push_item SET sent=0 WHERE id=?").bind(y.id).run()}
  }
  return shown.length
}
async function read(request){
  if(Number(request.headers.get("Content-Length")||0)>MAX)return null;
  const text=await request.text();if(text.length>MAX)return null;
  try{const v=JSON.parse(text);return v&&typeof v==="object"?v:null}catch{return null}
}
const text=(v,n)=>typeof v==="string"&&v.length<=n;
async function route(request,env,url){
  const path=url.pathname.slice("/api/push".length),post=request.method==="POST",q=(s,...a)=>env.DB.prepare(s).bind(...a);
  if(!post&&request.method!=="GET")return json({error:"Method not allowed"},405);
  if(post&&(request.headers.get("Origin")!==url.origin||!request.headers.get("Content-Type")?.startsWith("application/json")))return json({error:"허용되지 않은 요청입니다."},403);
  await ensure(env);
  if(path===""&&!post)return json({key:(await signing(env,url.origin)).pub,devices:listed(await devices(env))});
  if(!post)return json({error:"Not found"},404);
  const input=await read(request);if(!input)return json({error:"요청을 읽을 수 없습니다."},400);
  if(path==="/device"){
    const {endpoint,keys,name}=input;
    if(!service(endpoint)||!text(keys?.p256dh,120)||!text(keys?.auth,60)||!text(name,60))return json({error:"이 브라우저의 알림 주소를 쓸 수 없습니다."},400);
    try{if(raw(keys.p256dh).length!==65||raw(keys.auth).length!==16)throw 0}catch{return json({error:"이 브라우저의 알림 주소를 쓸 수 없습니다."},400)}
    const id=b64(await crypto.subtle.digest("SHA-256",enc(endpoint))).slice(0,22);
    if(!await q("SELECT id FROM push_device WHERE id=?",id).first()&&(await devices(env)).length>=10)return json({error:"알림 받는 기기가 10개입니다. 안 쓰는 기기를 먼저 지워 주세요."},400);
    if(text(input.old,40)&&input.old!==id)await q("DELETE FROM push_device WHERE id=?",input.old).run();
    await q("INSERT INTO push_device(id,endpoint,p256dh,auth,name,created_at) VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET p256dh=excluded.p256dh,auth=excluded.auth,name=excluded.name",id,endpoint,keys.p256dh,keys.auth,name,Date.now()).run();
    return json({id,devices:listed(await devices(env))})
  }
  if(path==="/remove"){if(!text(input.id,40))return json({error:"기기를 찾을 수 없습니다."},400);await q("DELETE FROM push_device WHERE id=?",input.id).run();return json({devices:listed(await devices(env))})}
  if(path==="/test"){
    const key=await signing(env,url.origin),list=await devices(env),got=await Promise.all(list.map(d=>deliver(env,key,d,{id:"test:"+Date.now(),title:"시험 알림",body:"이 기기로 로드맵 알림이 옵니다.",open:"list"})));
    return json({results:list.map((d,i)=>({id:d.id,name:d.name,result:got[i]})),devices:listed(await devices(env))})
  }
  if(path==="/snooze"){
    const minutes=Number(input.minutes);if(!text(input.id,300)||!Number.isInteger(minutes)||minutes<1||minutes>1440||!text(input.title,200)||!text(input.body,300)||!text(input.open,300))return json({error:"다시 알림을 정할 수 없습니다."},400);
    await quiet(env,input.id);const at=Date.now()+minutes*60000;await q("INSERT INTO push_item(id,at,title,body,open) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET at=excluded.at,sent=0","snooze:"+input.id.replace(/^snooze:/,""),at,input.title,input.body,input.open).run();
    return json({at})
  }
  if(path==="/quiet"){if(!text(input.id,300))return json({error:"알림을 찾을 수 없습니다."},400);await quiet(env,input.id);return json({ok:true})}
  if(path==="/items"){
    const {rev,items}=input;
    if(!Number.isSafeInteger(rev)||rev<0||!Array.isArray(items)||items.length>ITEMS||!items.every(x=>text(x?.id,300)&&!/^(snooze|many|test):/.test(x.id)&&Number.isSafeInteger(x.at)&&text(x.title,200)&&text(x.body,300)&&text(x.open,300))||new Set(items.map(x=>x.id)).size!==items.length)return json({error:"알림 목록이 올바르지 않습니다."},400);
    // A device that has not yet fetched the newest record must not replace the newer list.
    if(!await q("INSERT INTO push_rev(id,rev) VALUES(1,?1) ON CONFLICT(id) DO UPDATE SET rev=?1 WHERE push_rev.rev<=?1 RETURNING rev",rev).first())return json({error:"더 새로운 알림 목록이 있습니다."},409);
    const old=new Map((await q("SELECT id,at,title,body,open,sent FROM push_item WHERE id NOT LIKE 'snooze:%'").all()).results.map(x=>[x.id,x])),want=new Set(items.map(x=>x.id)),jobs=[];
    // A page that is open sends its list again every few seconds and leaves out what has just come due. Those belong to the minute run, not to the page.
    const now=Date.now();for(const [id,x] of old)if(!x.sent&&!want.has(id)&&x.at>now)jobs.push(q("DELETE FROM push_item WHERE id=? AND sent=0 AND at>?",id,now));
    for(const x of items){const o=old.get(x.id),first=base(x.id);if(first!==x.id&&!want.has(first)&&!old.has(first))continue;if(o?.sent||o&&o.at===x.at&&o.title===x.title&&o.body===x.body&&o.open===x.open)continue;jobs.push(q("INSERT INTO push_item(id,at,title,body,open) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET at=excluded.at,title=excluded.title,body=excluded.body,open=excluded.open WHERE push_item.sent=0",x.id,x.at,x.title,x.body,x.open))}
    for(let i=0;i<jobs.length;i+=50)await env.DB.batch(jobs.slice(i,i+50));
    return json({count:items.length,changed:jobs.length})
  }
  return json({error:"Not found"},404)
}
// The service worker only shows notifications and opens the page. It never stores or answers for the page itself.
const SW=`const ICON="data:image/png;base64,${ICON}",BADGE="data:image/png;base64,${BADGE}";
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",e=>e.waitUntil(self.clients.claim()));
self.addEventListener("push",e=>{let m={};try{m=e.data.json()}catch{}
 e.waitUntil(self.registration.showNotification(m.title||"로드맵 알림",{body:m.body||"",tag:m.id||"roadmap",renotify:true,requireInteraction:true,icon:ICON,badge:BADGE,lang:"ko",vibrate:[200,100,200],timestamp:Date.now(),data:m,actions:[...(m.left?[{action:"quiet",title:"다시 알림 끄기"}]:[]),...(m.open==="list"?[]:[{action:"snooze",title:"10분 뒤 다시"}])]}))});
const call=(path,body)=>fetch("/api/push"+path,{method:"POST",credentials:"same-origin",redirect:"error",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)}).then(r=>{if(!r.ok)throw 0});
const sorry=(title,m)=>self.registration.showNotification(title,{body:"로드맵을 열어 로그인한 뒤 다시 해 주세요. · "+(m.title||""),icon:ICON,badge:BADGE,data:{open:m.open||"list"}});
self.addEventListener("notificationclick",e=>{const m=e.notification.data||{};e.notification.close();
 if(e.action==="snooze"){e.waitUntil(call("/snooze",{id:String(m.id||""),minutes:10,title:m.title||"",body:m.body||"",open:m.open||"list"}).catch(()=>sorry("다시 알림을 정하지 못했습니다",m)));return}
 if(e.action==="quiet"){e.waitUntil(call("/quiet",{id:String(m.id||"")}).catch(()=>sorry("다시 알림을 끄지 못했습니다",m)));return}
 if(m.left)e.waitUntil(call("/quiet",{id:String(m.id||"")}).catch(()=>{}));
 e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(async all=>{const page=all.find(c=>new URL(c.url).pathname==="/");if(page){await page.focus();page.postMessage({remind:m.open||"list"});return}await self.clients.openWindow("/?remind="+encodeURIComponent(m.open||"list"))}))});`;
const file=(body,type)=>new Response(body,{headers:{"Content-Type":type,"Cache-Control":"private, no-cache","X-Content-Type-Options":"nosniff"}});
export async function push(request,env,url){
  if(url.pathname==="/sw.js")return file(SW,"text/javascript; charset=utf-8");
  if(url.pathname==="/icon-192.png")return file(raw(ICON),"image/png");
  if(url.pathname==="/manifest.webmanifest")return file(JSON.stringify({name:"LIFE ROADMAP",short_name:"로드맵",lang:"ko",start_url:"/",scope:"/",display:"standalone",background_color:"#33474f",theme_color:"#33474f",icons:[{src:"/icon-192.png",sizes:"192x192",type:"image/png",purpose:"any"}]}),"application/manifest+json; charset=utf-8");
  try{return await route(request,env,url)}catch{return json({error:"알림 저장소를 쓸 수 없습니다."},503)}
}
