// 독립 준비 (발품 노트): the page and its records. Reached only after the Worker has verified the owner.
// Every save is a new numbered version in its own table, so an older one can be restored. The roadmap snapshot is never read or changed here.
import page from "./independence.html";
const MAX=1500000,KEEP=120;
const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
export const SCHEMA=[
 "CREATE TABLE IF NOT EXISTS independence (v INTEGER PRIMARY KEY, data TEXT NOT NULL, stamp INTEGER NOT NULL)",
 "CREATE TABLE IF NOT EXISTS independence_key (id INTEGER PRIMARY KEY CHECK(id=1), k TEXT NOT NULL)"
];
let ready=null;
function ensure(env){return ready||=env.DB.batch(SCHEMA.map(q=>env.DB.prepare(q))).catch(e=>{ready=null;throw e})}
async function body(request){
  if(Number(request.headers.get("Content-Length")||0)>MAX+5000)return null;
  const reader=request.body?.getReader();if(!reader)return {};
  const chunks=[];let size=0;while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>MAX+5000){await reader.cancel();return null}chunks.push(value)}
  const out=new Uint8Array(size);let at=0;for(const c of chunks){out.set(c,at);at+=c.length}
  try{return JSON.parse(new TextDecoder().decode(out))||{}}catch{return {}}
}
const valid=d=>d?.version===1&&["properties","budget","criteria","tasks"].every(k=>Array.isArray(d[k]))&&d.budget.length===3&&!!d.prefs&&typeof d.prefs==="object";
async function route(request,env,url){
  const path=url.pathname.slice("/api/independence/".length),post=request.method==="POST",q=(s,...a)=>env.DB.prepare(s).bind(...a);
  if(!post&&request.method!=="GET")return json({error:"Method not allowed"},405);
  if(post&&(request.headers.get("Origin")!==url.origin||!request.headers.get("Content-Type")?.startsWith("application/json")))return json({error:"허용되지 않은 요청입니다."},403);
  await ensure(env);
  // The key only scrambles the unsent copy that a browser keeps while it is offline.
  if(path==="start"&&!post){
    const fresh=Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,"0")).join("");
    await q("INSERT INTO independence_key(id,k) VALUES(1,?) ON CONFLICT(id) DO NOTHING",fresh).run();
    return json({key:(await q("SELECT k FROM independence_key WHERE id=1").first()).k});
  }
  if(path==="history"&&!post)return json((await q("SELECT v,stamp FROM independence ORDER BY v DESC LIMIT 50").all()).results);
  if(path!=="data")return json({error:"Not found"},404);
  if(!post){
    const v=Number(url.searchParams.get("v")),since=Number(url.searchParams.get("since"));
    const row=v?await q("SELECT v,data FROM independence WHERE v=?",v).first():await q("SELECT v,CASE WHEN v=? THEN NULL ELSE data END AS data FROM independence ORDER BY v DESC LIMIT 1",since||0).first();
    return json({v:row?.v||0,data:row?.data?JSON.parse(row.data):null});
  }
  const input=await body(request);if(!input)return json({error:"기록이 너무 큽니다."},413);
  const {base,data}=input;if(!Number.isSafeInteger(base)||base<0||!valid(data))return json({error:"기록 형식이 올바르지 않습니다."},400);
  const raw=JSON.stringify(data);if(new TextEncoder().encode(raw).length>MAX)return json({error:"기록이 너무 큽니다."},413);
  // Saved only on top of the newest version, so two devices never overwrite each other.
  const row=await q("INSERT INTO independence(v,data,stamp) SELECT ?1,?2,?3 WHERE COALESCE((SELECT MAX(v) FROM independence),0)=?4 ON CONFLICT(v) DO NOTHING RETURNING v",base+1,raw,Math.floor(Date.now()/1000),base).first();
  if(!row)return json({error:"다른 기기에서 먼저 저장했습니다."},409);
  if(row.v%20===0)await q("DELETE FROM independence WHERE v<?",row.v-KEEP).run();
  return json({v:row.v});
}
export async function independence(request,env,url){
  if(url.pathname==="/independence"||url.pathname==="/independence/"){
    if(!["GET","HEAD"].includes(request.method))return json({error:"Method not allowed"},405);
    return new Response(request.method==="HEAD"?null:page,{headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Content-Security-Policy":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"}});
  }
  try{return await route(request,env,url)}catch(e){console.error("independence",e?.message);return json({error:"저장소에 연결하지 못했습니다."},503)}
}
