// Idea vault API. Every route is reached only after the Worker has verified the owner.
// Ideas live in their own tables. The roadmap snapshot is only read, to follow tasks made from ideas.
import page from "./ideas.html";
const MAX_BODY=2600000,MAX_DOC=900000,MAX_IMAGE=1400000,PICKS=2;
const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
const fail=(status,error)=>Object.assign(Error(error),{status});
const ID=/^[A-Za-z0-9_-]{1,64}$/;
export const SCHEMA=[
 "CREATE TABLE IF NOT EXISTS idea (id TEXT PRIMARY KEY, space TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, doc TEXT NOT NULL, pick INTEGER NOT NULL DEFAULT 0, done_at TEXT, deleted_at TEXT, created_at TEXT NOT NULL, seen_at TEXT NOT NULL, updated_at TEXT NOT NULL, rev INTEGER NOT NULL DEFAULT 1)",
 "CREATE TABLE IF NOT EXISTS idea_config (id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL, rev INTEGER NOT NULL)",
 "CREATE TABLE IF NOT EXISTS idea_image (id TEXT PRIMARY KEY, mime TEXT NOT NULL, data BLOB NOT NULL, created_at TEXT NOT NULL)",
 "CREATE TABLE IF NOT EXISTS idea_task (idea_id TEXT PRIMARY KEY, state TEXT NOT NULL)",
 "CREATE TABLE IF NOT EXISTS idea_book (id TEXT PRIMARY KEY, doc TEXT NOT NULL, deleted_at TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL, rev INTEGER NOT NULL DEFAULT 1)"
];
let ready=null;
function ensure(env){return ready||=env.DB.batch(SCHEMA.map(q=>env.DB.prepare(q))).catch(e=>{ready=null;throw e})}
async function bytes(request,max){
  if(Number(request.headers.get("Content-Length")||0)>max)throw fail(413,"내용이 너무 큽니다.");
  const reader=request.body?.getReader();if(!reader)throw fail(400,"내용이 없습니다.");
  const chunks=[];let size=0;while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>max){await reader.cancel();throw fail(413,"내용이 너무 큽니다.")}chunks.push(value)}
  const out=new Uint8Array(size);let at=0;for(const c of chunks){out.set(c,at);at+=c.length}return out
}
async function body(request){try{return JSON.parse(new TextDecoder().decode(await bytes(request,MAX_BODY)))}catch(e){throw e.status?e:fail(400,"형식이 올바르지 않습니다.")}}
const str=(v,max)=>{if(typeof v!=="string"||v.length>max)throw fail(400,"입력 형식이 올바르지 않습니다.");return v};
const key=(v,empty=false)=>{if(empty&&v==="")return "";if(typeof v!=="string"||!ID.test(v))throw fail(400,"분류 정보가 올바르지 않습니다.");return v};
const web=v=>{try{return ["http:","https:"].includes(new URL(v).protocol)}catch{return false}};
function cleanDoc(d){
  if(!d||!Array.isArray(d.sections)||!Array.isArray(d.links)||!Array.isArray(d.images)||d.sections.length>300||d.links.length>100||d.images.length>60)throw fail(400,"메모 형식이 올바르지 않습니다.");
  const doc={sections:d.sections.map(s=>({id:key(s?.id),title:str(s.title,500),text:str(s.text,400000)})),
   links:d.links.map(l=>{if(!web(l?.url))throw fail(400,"링크 주소가 올바르지 않습니다.");return {url:str(l.url,3000),title:str(l.title??"",500),thumb:web(l.thumb)?str(l.thumb,2000):""}}),images:d.images.map(i=>key(i))};
  if(d.from)doc.from=str(d.from,200);
  const text=JSON.stringify(doc);if(new TextEncoder().encode(text).length>MAX_DOC)throw fail(413,"메모 하나에 담기에는 내용이 너무 깁니다.");return text
}
const row=r=>({id:r.id,space:r.space,kind:r.kind,title:r.title,doc:JSON.parse(r.doc),pick:!!r.pick,doneAt:r.done_at,deletedAt:r.deleted_at,createdAt:r.created_at,seenAt:r.seen_at,rev:r.rev});
const day=v=>{if(v==null||v==="")return "";if(!/^\d{4}-\d{2}-\d{2}$/.test(v))throw fail(400,"날짜 형식이 올바르지 않습니다.");return v};
function cleanBook(b){
  if(!b||!["want","reading","done"].includes(b.status)||!Array.isArray(b.lines)||b.lines.length>3000||!Number.isInteger(b.stars)||b.stars<0||b.stars>5)throw fail(400,"책 정보가 올바르지 않습니다.");
  const title=str(b.title,300).trim();if(!title)throw fail(400,"책 제목을 입력해 주세요.");
  const text=JSON.stringify({title,author:str(b.author??"",300),tag:str(b.tag??"",60),status:b.status,stars:b.stars,start:day(b.start),end:day(b.end),lines:b.lines.map(l=>({id:key(l?.id),text:str(l.text,20000),star:!!l.star,sent:!!l.sent,group:str(l.group??"",60)}))});
  if(new TextEncoder().encode(text).length>MAX_DOC)throw fail(413,"책 한 권에 담기에는 문장이 너무 많습니다.");return text
}
const book=r=>({id:r.id,doc:JSON.parse(r.doc),deletedAt:r.deleted_at,createdAt:r.created_at,rev:r.rev});
function cleanConfig(c){
  if(!c||!Array.isArray(c.spaces)||c.spaces.length>30)throw fail(400,"분류 설정이 올바르지 않습니다.");
  const seen=new Set(),once=v=>{key(v);if(seen.has(v))throw fail(400,"분류가 중복되었습니다.");seen.add(v);return v},name=v=>{const s=str(v,60).trim();if(!s)throw fail(400,"분류 이름을 입력해 주세요.");return s};
  return {spaces:c.spaces.map(s=>{if(!Array.isArray(s?.kinds)||!s.kinds.length||s.kinds.length>40)throw fail(400,"탭마다 분류가 하나 이상 필요합니다.");return {id:once(s.id),name:name(s.name),kinds:s.kinds.map(k=>({id:once(k?.id),name:name(k.name)}))}})}
}
async function linkInfo(raw){
  let u;try{u=new URL(raw)}catch{throw fail(400,"링크 주소가 올바르지 않습니다.")}
  const host=u.hostname.replace(/^(www|m)\./,"");
  // Fixed endpoints only: the saved address is passed as a parameter and never fetched itself.
  const base=["youtube.com","youtu.be"].includes(host)?"https://www.youtube.com/oembed?format=json&url=":host==="tiktok.com"||host.endsWith(".tiktok.com")?"https://www.tiktok.com/oembed?url=":"";
  if(!base)return {title:"",thumb:""};
  try{const res=await fetch(base+encodeURIComponent(u.href),{signal:AbortSignal.timeout(6000)});if(!res.ok)return {title:"",thumb:""};const d=await res.json();return {title:String(d.title||"").slice(0,300),thumb:web(d.thumbnail_url)?String(d.thumbnail_url).slice(0,2000):""}}catch{return {title:"",thumb:""}}
}
// A task keeps the id of the idea it came from. Only changes since the last look are applied:
// taken as a task -> no longer a candidate, finished -> done, finish undone -> back, task removed -> ordinary idea.
const LINKS=`WITH s AS (SELECT body FROM state WHERE id=1 AND instr(body,'"ideaId"')>0),
 t AS MATERIALIZED (SELECT json_extract(j.value,'$.id') id,json_extract(j.value,'$.ideaId') idea,json_extract(j.value,'$.archivedAt') gone FROM s,json_each(s.body,'$.tasks') j WHERE json_extract(j.value,'$.ideaId') IS NOT NULL),
 e AS MATERIALIZED (SELECT DISTINCT json_extract(j.value,'$.taskId') task FROM s,json_each(s.body,'$.executions') j WHERE json_extract(j.value,'$.doneAt') IS NOT NULL AND COALESCE(json_extract(j.value,'$.result'),'')<>'failure')
 SELECT t.idea idea,MAX(e.task IS NOT NULL) done,MAX(t.gone IS NULL) live FROM t LEFT JOIN e ON e.task=t.id GROUP BY t.idea`;
async function followTasks(db,now){
  let links,old;try{[links,old]=(await db.batch([db.prepare(LINKS),db.prepare("SELECT idea_id,state FROM idea_task")])).map(r=>r.results)}catch(e){console.error("task link",e?.message);return}
  const next=new Map(links.filter(r=>r.done||r.live).map(r=>[String(r.idea),r.done?"done":"doing"])),was=new Map(old.map(r=>[r.idea_id,r.state])),q=[];
  for(const [id,state] of next){if(was.get(id)===state)continue;
    q.push(state==="done"?db.prepare("UPDATE idea SET done_at=COALESCE(done_at,?1),pick=0,updated_at=?1,rev=rev+1 WHERE id=?2").bind(now,id):db.prepare("UPDATE idea SET done_at=CASE WHEN ?3 THEN NULL ELSE done_at END,pick=0,updated_at=?1,rev=rev+1 WHERE id=?2").bind(now,id,was.get(id)==="done"?1:0),
     db.prepare("INSERT INTO idea_task(idea_id,state) VALUES(?,?) ON CONFLICT(idea_id) DO UPDATE SET state=excluded.state").bind(id,state))}
  for(const id of was.keys())if(!next.has(id))q.push(db.prepare("DELETE FROM idea_task WHERE idea_id=?").bind(id));
  if(q.length)await db.batch(q)
}
async function route(request,env,url){
  const path=url.pathname,method=request.method,now=new Date().toISOString(),db=env.DB;
  if(method!=="GET"&&request.headers.get("Origin")!==url.origin)throw fail(403,"허용되지 않은 요청입니다.");
  if(["POST","PUT"].includes(method)&&path!=="/api/ideas/image"&&!request.headers.get("Content-Type")?.startsWith("application/json"))throw fail(403,"허용되지 않은 형식입니다.");
  if(path==="/api/ideas/link"&&method==="GET")return json(await linkInfo(url.searchParams.get("url")||""));
  await ensure(env);
  if(method==="GET"&&(path==="/api/ideas"||path==="/api/ideas/picks"))await followTasks(db,now);
  if(path==="/api/ideas"&&method==="GET"){
    const [items,config,tasks]=await db.batch([db.prepare("SELECT * FROM idea ORDER BY created_at DESC, id"),db.prepare("SELECT body,rev FROM idea_config WHERE id=1"),db.prepare("SELECT idea_id FROM idea_task WHERE state='doing'")]);
    const c=config.results[0];return json({ideas:items.results.map(row),doing:tasks.results.map(r=>r.idea_id),config:c?JSON.parse(c.body):null,configRev:c?.rev||0});
  }
  if(path==="/api/ideas/picks"&&method==="GET"){
    const [items,config]=await db.batch([db.prepare(url.searchParams.get("all")?"SELECT id,space,kind,title,pick FROM idea WHERE done_at IS NULL AND deleted_at IS NULL ORDER BY pick DESC,updated_at DESC LIMIT 1000":"SELECT id,space,kind,title,pick FROM idea WHERE pick=1 AND done_at IS NULL AND deleted_at IS NULL ORDER BY space,updated_at DESC LIMIT 60"),db.prepare("SELECT body FROM idea_config WHERE id=1")]);
    const names=new Map();for(const s of config.results[0]?JSON.parse(config.results[0].body).spaces:[]){names.set(s.id,s.name);for(const k of s.kinds)names.set(k.id,k.name)}
    return json({picks:items.results.map(r=>({id:r.id,space:names.get(r.space)||"미분류",kind:names.get(r.kind)||"",title:r.title,pick:!!r.pick}))});
  }
  if(path==="/api/ideas"&&method==="POST"){
    const list=(await body(request)).ideas;if(!Array.isArray(list)||!list.length||list.length>200)throw fail(400,"저장할 내용이 없습니다.");
    const rows=list.map(i=>{const at=typeof i?.createdAt==="string"&&Number.isFinite(Date.parse(i.createdAt))?new Date(i.createdAt).toISOString():now;return [key(i?.id),key(i.space,true),key(i.kind,true),str(i.title,1000),cleanDoc(i.doc),at,at,now]});
    // A repeated request with the same ids is harmless, so a retry never duplicates an idea.
    await db.batch(rows.map(r=>db.prepare("INSERT INTO idea(id,space,kind,title,doc,created_at,seen_at,updated_at) VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING").bind(...r)));
    const saved=[];for(const r of rows)saved.push(row(await db.prepare("SELECT * FROM idea WHERE id=?").bind(r[0]).first()));return json({ideas:saved});
  }
  if(path==="/api/ideas/books"&&method==="GET")return json({books:(await db.prepare("SELECT * FROM idea_book ORDER BY created_at DESC, id").all()).results.map(book)});
  if(path==="/api/ideas/books"&&method==="POST"){
    const list=(await body(request)).books;if(!Array.isArray(list)||!list.length||list.length>100)throw fail(400,"저장할 책이 없습니다.");
    const rows=list.map(b=>[key(b?.id),cleanBook(b.doc),typeof b.createdAt==="string"&&Number.isFinite(Date.parse(b.createdAt))?new Date(b.createdAt).toISOString():now,now]);
    await db.batch(rows.map(r=>db.prepare("INSERT INTO idea_book(id,doc,created_at,updated_at) VALUES(?,?,?,?) ON CONFLICT(id) DO NOTHING").bind(...r)));
    const saved=[];for(const r of rows)saved.push(book(await db.prepare("SELECT * FROM idea_book WHERE id=?").bind(r[0]).first()));return json({books:saved});
  }
  if(path==="/api/ideas/config"&&method==="PUT"){
    const input=await body(request),config=cleanConfig(input.config),base=input.rev;if(!Number.isSafeInteger(base)||base<0)throw fail(400,"버전 정보가 없습니다.");
    const used=(await db.prepare("SELECT DISTINCT space,kind FROM idea").all()).results,ok=new Set(["|",...config.spaces.flatMap(s=>s.kinds.map(k=>s.id+"|"+k.id))]);
    if(used.some(u=>!ok.has(u.space+"|"+u.kind)))throw fail(422,"아이디어가 들어 있는 분류는 삭제할 수 없습니다. 휴지통에 있는 것도 포함됩니다.");
    const text=JSON.stringify(config),r=base===0?await db.prepare("INSERT INTO idea_config(id,body,rev) VALUES(1,?,1) ON CONFLICT(id) DO NOTHING RETURNING rev").bind(text).first():await db.prepare("UPDATE idea_config SET body=?,rev=rev+1 WHERE id=1 AND rev=? RETURNING rev").bind(text,base).first();
    if(!r)throw fail(409,"다른 화면에서 분류가 바뀌었습니다. 새로고침해 주세요.");return json({config,configRev:r.rev});
  }
  if(path==="/api/ideas/image"&&method==="POST"){
    const mime=request.headers.get("Content-Type")||"";if(!["image/jpeg","image/png","image/webp"].includes(mime))throw fail(415,"지원하지 않는 이미지입니다.");
    const data=await bytes(request,MAX_IMAGE),id=crypto.randomUUID();if(!data.length)throw fail(400,"이미지가 비어 있습니다.");
    await db.prepare("INSERT INTO idea_image(id,mime,data,created_at) VALUES(?,?,?,?)").bind(id,mime,data.buffer,now).run();return json({id});
  }
  let m=path.match(/^\/api\/ideas\/image\/([A-Za-z0-9_-]{1,64})$/);
  if(m&&method==="GET"){const r=await db.prepare("SELECT mime,data FROM idea_image WHERE id=?").bind(m[1]).first();if(!r)throw fail(404,"이미지를 찾을 수 없습니다.");return new Response(new Uint8Array(r.data),{headers:{"Content-Type":r.mime,"Cache-Control":"private, max-age=31536000, immutable","X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'none'; sandbox"}})}
  m=path.match(/^\/api\/ideas\/book\/([A-Za-z0-9_-]{1,64})$/);
  if(m&&method==="PUT"){
    const b=await body(request),doc=cleanBook(b.doc);if(!Number.isSafeInteger(b.rev))throw fail(400,"버전 정보가 없습니다.");
    const r=await db.prepare("UPDATE idea_book SET doc=?1,deleted_at=CASE WHEN ?2 IS NULL THEN NULL ELSE COALESCE(deleted_at,?2) END,updated_at=?3,rev=rev+1 WHERE id=?4 AND rev=?5 RETURNING *").bind(doc,b.deletedAt?now:null,now,m[1],b.rev).first();
    if(r)return json({book:book(r)});
    const current=await db.prepare("SELECT * FROM idea_book WHERE id=?").bind(m[1]).first();if(!current)throw fail(404,"책을 찾을 수 없습니다.");
    return json({error:"다른 화면에서 먼저 수정했습니다.",book:book(current)},409);
  }
  m=path.match(/^\/api\/ideas\/item\/([A-Za-z0-9_-]{1,64})$/);
  if(m&&method==="PUT"){
    const i=await body(request),v=[key(i.space,true),key(i.kind,true),str(i.title,1000),cleanDoc(i.doc),i.pick&&!i.doneAt&&!i.deletedAt?1:0,i.doneAt?now:null,i.deletedAt?now:null,i.seen?now:null];
    if(!Number.isSafeInteger(i.rev))throw fail(400,"버전 정보가 없습니다.");
    if(v[4]){const n=(await db.prepare("SELECT COUNT(*) n FROM idea WHERE pick=1 AND done_at IS NULL AND deleted_at IS NULL AND space=? AND id<>?").bind(v[0],m[1]).first()).n;if(n>=PICKS)throw fail(422,"이번 주 후보는 탭마다 "+PICKS+"개까지입니다. 다른 후보를 먼저 빼 주세요.")}
    const r=await db.prepare("UPDATE idea SET space=?1,kind=?2,title=?3,doc=?4,pick=?5,done_at=CASE WHEN ?6 IS NULL THEN NULL ELSE COALESCE(done_at,?6) END,deleted_at=CASE WHEN ?7 IS NULL THEN NULL ELSE COALESCE(deleted_at,?7) END,seen_at=COALESCE(?8,seen_at),updated_at=?9,rev=rev+1 WHERE id=?10 AND rev=?11 RETURNING *").bind(...v,now,m[1],i.rev).first();
    if(r)return json({idea:row(r)});
    const current=await db.prepare("SELECT * FROM idea WHERE id=?").bind(m[1]).first();if(!current)throw fail(404,"아이디어를 찾을 수 없습니다.");
    return json({error:"다른 화면에서 먼저 수정했습니다.",idea:row(current)},409);
  }
  throw fail(404,"Not found")
}
export async function ideas(request,env,url){
  if(url.pathname==="/ideas"||url.pathname==="/ideas/"){
    if(!["GET","HEAD"].includes(request.method))return json({error:"Method not allowed"},405);
    return new Response(request.method==="HEAD"?null:page,{headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Content-Security-Policy":"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' blob: data: https:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"}});
  }
  try{return await route(request,env,url)}catch(e){return e.status?json({error:e.message},e.status):json({error:"저장소에 연결하지 못했습니다. 잠시 후 다시 시도해 주세요."},503)}
}
