// Private, single-owner Cloudflare Worker. No personal data or secrets in source.
import {ideas} from "./ideas.mjs";
import {briefing} from "./briefing.mjs";
import {market} from "./market.mjs";
import {independence} from "./independence.mjs";
import {finder,step,post} from "./finder.mjs";
import {push,tick} from "./push.mjs";
const MAX=1800000;
const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
const decode=s=>Uint8Array.from(atob(s.replace(/-/g,"+").replace(/_/g,"/").padEnd(Math.ceil(s.length/4)*4,"=")),c=>c.charCodeAt(0));
const parse=s=>JSON.parse(new TextDecoder().decode(decode(s)));
let cache=null;
async function authorized(request,env){
  const team=env.ACCESS_TEAM_DOMAIN, audience=env.ACCESS_AUD, owner=env.OWNER_EMAIL;
  if(!team||!audience||!owner||!/^[a-z0-9-]+\.cloudflareaccess\.com$/.test(team))return false;
  const token=request.headers.get("Cf-Access-Jwt-Assertion");if(!token)return false;
  try{
    const parts=token.split(".");if(parts.length!==3)return false;
    const [h,p,s]=parts,header=parse(h),claims=parse(p),now=Date.now()/1000;
    if(header.alg!=="RS256"||typeof header.kid!=="string"||claims.iss!=="https://"+team||!Array.isArray(claims.aud)||!claims.aud.includes(audience)||!Number.isFinite(claims.exp)||claims.exp<=now||(claims.nbf!=null&&(!Number.isFinite(claims.nbf)||claims.nbf>now))||typeof claims.email!=="string"||claims.email.toLowerCase()!==owner.toLowerCase())return false;
    if(!cache||cache.team!==team||cache.expires<Date.now()||!cache.keys.some(k=>k.kid===header.kid)){
      const res=await fetch("https://"+team+"/cdn-cgi/access/certs",{redirect:"manual"});if(!res.ok)return false;
      const obj=await res.json();if(!Array.isArray(obj.keys))return false;
      cache={team,expires:Date.now()+300000,keys:obj.keys};
    }
    const jwk=cache.keys.find(k=>k.kid===header.kid&&k.kty==="RSA");if(!jwk)return false;
    const key=await crypto.subtle.importKey("jwk",jwk,{name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"},false,["verify"]);
    return await crypto.subtle.verify("RSASSA-PKCS1-v1_5",key,decode(s),new TextEncoder().encode(h+"."+p));
  }catch{return false}
}
function valid(data){
  if(!data||data.schemaVersion!==1||!Array.isArray(data.roadmap?.goals)||!Array.isArray(data.categories)||!Array.isArray(data.tasks)||!Array.isArray(data.executions)||!data.notes||typeof data.notes!=="object")return false;
  const ids=a=>new Set(a.map(x=>x?.id));
  const cats=ids(data.categories),tasks=ids(data.tasks),execs=ids(data.executions),goals=ids(data.roadmap.goals);
  if([[cats,data.categories],[tasks,data.tasks],[execs,data.executions],[goals,data.roadmap.goals]].some(([set,a])=>set.size!==a.length||[...set].some(x=>typeof x!=="string"||!x)))return false;
  return data.tasks.every(t=>typeof t.title==="string"&&t.title.trim()&&cats.has(t.category))&&data.executions.every(e=>tasks.has(e.taskId)&&typeof e.date==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(e.date));
}
export default {async fetch(request,env){
  if(!await authorized(request,env))return json({error:"Access required"},403);
  const url=new URL(request.url),path=url.pathname;
  if(/^\/(api\/)?ideas(\/|$)/.test(path))return ideas(request,env,url);
  if(/^\/(api\/)?independence(\/|$)/.test(path))return independence(request,env,url);
  if(path==="/api/briefing")return briefing(request,env,url);
  if(path==="/market"||path==="/api/market"||path==="/api/team"||path==="/api/steps")return market(request,env,url);
  if(path==="/api/found")return finder(request,env,url);
  if(/^\/api\/push(\/|$)/.test(path)||["/sw.js","/manifest.webmanifest","/icon-192.png"].includes(path))return push(request,env,url);
  if(!path.startsWith("/api/")){
    if(!["GET","HEAD"].includes(request.method))return json({error:"Method not allowed"},405);
    const response=await env.ASSETS.fetch(request);const headers=new Headers(response.headers);headers.set("Cache-Control","private, no-store");return new Response(response.body,{status:response.status,headers});
  }
  try{
    if(path==="/api/state"&&request.method==="GET"){
      const row=await env.DB.prepare("SELECT revision,body,updated_at FROM state WHERE id=1").first();
      return json(row?{revision:row.revision,data:JSON.parse(row.body),updatedAt:row.updated_at}:{revision:0,data:null,updatedAt:null});
    }
    if(path==="/api/state"&&request.method==="PUT"){
      if(request.headers.get("Origin")!==url.origin||!request.headers.get("Content-Type")?.startsWith("application/json"))return json({error:"Invalid origin or content type"},403);
      const declared=Number(request.headers.get("Content-Length")||0);if(declared>MAX+5000)return json({error:"Snapshot too large"},413);
      const reader=request.body?.getReader();if(!reader)return json({error:"Body required"},400);
      const chunks=[];let size=0;while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>MAX+5000){await reader.cancel();return json({error:"Snapshot too large"},413)}chunks.push(value)}
      const bytes=new Uint8Array(size);let offset=0;for(const c of chunks){bytes.set(c,offset);offset+=c.length}
      let input;try{input=JSON.parse(new TextDecoder().decode(bytes))}catch{return json({error:"Invalid JSON"},400)}
      if(!Number.isSafeInteger(input.baseRevision)||input.baseRevision<0||!valid(input.data))return json({error:"Invalid snapshot"},400);
      const body=JSON.stringify(input.data);if(new TextEncoder().encode(body).length>MAX)return json({error:"Snapshot too large"},413);
      const now=new Date().toISOString(),base=input.baseRevision;
      // RETURNING checks the actual state row, not total changes including backup triggers.
      const result=base===0?await env.DB.prepare("INSERT INTO state(id,revision,body,updated_at) VALUES(1,1,?,?) ON CONFLICT(id) DO NOTHING RETURNING revision,updated_at").bind(body,now).first():await env.DB.prepare("UPDATE state SET revision=revision+1,body=?,updated_at=? WHERE id=1 AND revision=? RETURNING revision,updated_at").bind(body,now,base).first();
      if(!result)return json({error:"Revision conflict"},409);
      return json({revision:result.revision,updatedAt:result.updated_at});
    }
    if(path==="/api/backups"&&request.method==="GET"){
      const rows=await env.DB.prepare("SELECT day,revision,updated_at FROM daily_backup ORDER BY day DESC LIMIT 30").all();return json({backups:rows.results});
    }
    if(path==="/api/backup"&&request.method==="GET"){
      const day=url.searchParams.get("day");if(!/^\d{4}-\d{2}-\d{2}$/.test(day||""))return json({error:"Invalid date"},400);
      const row=await env.DB.prepare("SELECT body FROM daily_backup WHERE day=?").bind(day).first();return row?json(JSON.parse(row.body)):json({error:"Not found"},404);
    }
    return json({error:"Not found"},404);
  }catch{return json({error:"Storage unavailable"},503)}
},
// Every 5 minutes between 04:00 and 05:55 in Korea, and again from 09:00 when the free daily allowance starts anew, in case the morning failed; does nothing without the YouTube key or once the day is finished.
// The every-minute run only sends due reminders; the finder keeps its own times.
async scheduled(event,env){if(event?.cron==="* * * * *")return void await tick(env);try{await post(env)}catch{}await step(env)}};

// Initial Workers Builds deployment after Git repository connection.
