// A mailbox that can only be written to. The AI that searches Instagram, Threads and TikTok leaves its finds here;
// the roadmap reads them over a private service binding. It has no access to the roadmap or its records.
import {DurableObject,WorkerEntrypoint} from "cloudflare:workers";
const MAX=60000,A_DAY=12,KEEP=30*864e5;
export class Box extends DurableObject{
  constructor(ctx,env){super(ctx,env);this.sql=ctx.storage.sql;this.sql.exec("CREATE TABLE IF NOT EXISTS item(id INTEGER PRIMARY KEY AUTOINCREMENT,at TEXT NOT NULL,body TEXT NOT NULL)");this.sql.exec("CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY,v TEXT NOT NULL)")}
  /* The secret part of the address is made here on first use, so it is never in the source. */
  secret(){let v=this.sql.exec("SELECT v FROM meta WHERE k='key'").toArray()[0]?.v;if(!v){v=[...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,"0")).join("");this.sql.exec("INSERT INTO meta VALUES('key',?)",v)}return v}
  known(key){const a=new TextEncoder().encode(String(key)),b=new TextEncoder().encode(this.secret());return a.length===b.length&&crypto.subtle.timingSafeEqual(a,b)}
  add(key,body){
    if(!this.known(key))return {status:404};if(!body.trim())return {status:400,error:"내용이 비어 있습니다."};if(body.length>MAX)return {status:413,error:"내용이 너무 깁니다. "+MAX+"자까지 넣을 수 있습니다."};
    const now=Date.now();this.sql.exec("DELETE FROM item WHERE at<?",new Date(now-KEEP).toISOString());
    if(this.sql.exec("SELECT count(*) n FROM item WHERE at>?",new Date(now-864e5).toISOString()).one().n>=A_DAY)return {status:429,error:"하루에 넣을 수 있는 횟수를 넘었습니다."};
    const same=this.sql.exec("SELECT id FROM item WHERE body=? LIMIT 1",body).toArray()[0];if(!same)this.sql.exec("INSERT INTO item(at,body) VALUES(?,?)",new Date(now).toISOString(),body);
    return {status:200,length:body.length,links:new Set(body.match(/https:\/\/[^\s)\]"'<>]+/g)||[]).size,same:!!same}
  }
  list(days){return this.sql.exec("SELECT id,at,body FROM item WHERE at>? ORDER BY id DESC LIMIT 20",new Date(Date.now()-days*864e5).toISOString()).toArray()}
}
const box=env=>env.BOX.get(env.BOX.idFromName("main"));
/* Only the roadmap can call these: a named entrypoint has no public address. */
export class Inside extends WorkerEntrypoint{
  async address(){return "/in/"+await box(this.env).secret()}
  async list(days=3){return box(this.env).list(Math.min(30,Math.max(1,+days||3)))}
}
const page=(status,text,form)=>new Response('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>찾은 콘텐츠 넣기</title><style>body{font:16px/1.6 system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 16px}textarea{width:100%;height:50vh;font:14px/1.5 inherit;box-sizing:border-box}button{font:inherit;padding:10px 20px;margin-top:10px}</style><h1>찾은 콘텐츠 넣기</h1><p id="result">'+text+'</p>'+(form?'<form method="post"><textarea name="body" required maxlength="'+MAX+'" aria-label="찾은 콘텐츠"></textarea><br><button type="submit">저장</button></form>':'')+'</html>',{status,headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"no-store","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY","X-Content-Type-Options":"nosniff","Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'"}});
export default {async fetch(request,env){
  const key=new URL(request.url).pathname.match(/^\/in\/([0-9a-f]{32})$/)?.[1],none=()=>page(404,"없는 주소입니다.");if(!key)return none();
  if(request.method==="GET")return await box(env).known(key)?page(200,"찾은 콘텐츠를 아래 칸에 붙여 넣고 저장을 누르세요. 이곳은 넣기만 되고, 넣은 내용은 다시 볼 수 없습니다.",true):none();
  if(request.method!=="POST")return page(405,"허용되지 않은 요청입니다.");
  if(+request.headers.get("Content-Length")>400000)return page(413,"내용이 너무 깁니다.");
  let body="";try{const type=request.headers.get("Content-Type")||"";body=/form/.test(type)?String((await request.formData()).get("body")||""):await request.text()}catch{return page(400,"내용을 읽지 못했습니다.")}
  const r=await box(env).add(key,body);if(r.status===404)return none();
  return r.status===200?page(200,(r.same?"이미 저장된 내용입니다. ":"저장했습니다. ")+r.length+"자, 링크 "+r.links+"개"):page(r.status,r.error,r.status!==429)
}};
