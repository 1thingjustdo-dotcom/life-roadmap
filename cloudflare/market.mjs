// Market map (V5.44): competitors, idea verdicts and revenue numbers shared by the owner and the AI team.
// The one copy lives in the private ai-team repository, branch claude/market, file market.json. AIs edit that file there;
// the owner edits it through this route. Reached only after the Worker has verified the owner. Same key as the briefing.
import page from "./market.html";
const REPO="1thingjustdo-dotcom/ai-team",BRANCH="claude/market",FILE="market.json",MAX=600000;
const json=(data,status=200)=>new Response(JSON.stringify(data),{status,headers:{"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
const fail=(status,error,extra)=>Object.assign(Error(error),{status,extra});
const LISTS=["competitors","ideas","posts"],ID=/^[A-Za-z0-9_-]{1,64}$/;
const FIELDS={
 competitors:{name:200,url:2000,platform:60,lang:40,grade:20,state:20,face:40,format:2000,sells:2000,price:1000,proof:2000,learn:3000,caution:3000,started:10,lastPost:10,checkedAt:10,found:10,fav:10,source:2000,followers:0,medianViews:0},
 ideas:{title:300,verdict:20,why:3000,against:3000,next:2000,by:60,date:10},
 posts:{title:300,url:2000,account:64,sns:20,kind:20,posted:10,note:2000,checkedAt:10,found:10,fav:10,views:0,likes:0,comments:0,shares:0,times:0}
};
const day=v=>v===""||/^\d{4}-\d{2}(-\d{2})?$/.test(v);
function clean(list,v){
  if(!v||typeof v!=="object"||!ID.test(v.id||""))throw fail(400,"항목 형식이 올바르지 않습니다.");
  const out={id:v.id};
  for(const [k,max] of Object.entries(FIELDS[list])){const x=v[k];
    if(max===0){if(x==null||x===""){out[k]=null;continue}if(!Number.isFinite(x)||x<0||x>1e12)throw fail(400,"숫자 형식이 올바르지 않습니다.");out[k]=x;continue}
    if(x==null){out[k]="";continue}if(typeof x!=="string"||x.length>max)throw fail(400,"입력이 너무 길거나 형식이 다릅니다.");out[k]=x.trim()}
  for(const k of ["started","lastPost","checkedAt","date","posted","found","fav"])if(k in out&&!day(out[k]))throw fail(400,"날짜는 2026-12 또는 2026-12-27 형식으로 적어 주세요.");
  for(const k of ["url","source"])if(out[k]&&!/^https?:\/\//.test(out[k]))throw fail(400,"링크는 http로 시작해야 합니다.");
  if(!(out.name||out.title))throw fail(400,"이름을 입력해 주세요.");return out
}
const NUMBERS=["goal","fixed","posts","impressions","views","visits","orders","revenue","cost"];
function cleanMoney(m){
  if(!m||typeof m!=="object"||!Array.isArray(m.products)||m.products.length>20)throw fail(400,"수익 계산 형식이 올바르지 않습니다.");
  const num=v=>{if(v==null||v==="")return null;if(!Number.isFinite(v)||v<0||v>1e12)throw fail(400,"숫자 형식이 올바르지 않습니다.");return v},out={month:/^\d{4}-\d{2}$/.test(m.month||"")?m.month:""};
  for(const k of NUMBERS)out[k]=num(m[k]);
  // The columns of the product table: which ones, in what order, under what name. Own ones carry a kind and their values sit in product.extra.
  const own=new Map();
  if(m.columns!=null){
    if(!Array.isArray(m.columns)||m.columns.length>24||new Set(m.columns.map(c=>c?.id)).size!==m.columns.length)throw fail(400,"표 항목 형식이 올바르지 않습니다.");
    out.columns=m.columns.map(c=>{if(!ID.test(c?.id||"")||typeof c.name!=="string"||!c.name.trim()||c.name.length>40||c.kind!=null&&!["cost","number","text"].includes(c.kind))throw fail(400,"표 항목 형식이 올바르지 않습니다.");if(c.kind)own.set(c.id,c.kind);return {id:c.id,name:c.name.trim(),...(c.kind?{kind:c.kind}:{})}})
  }
  const extra=x=>{const e={};for(const [id,kind] of own){const v=x?.[id];if(v==null||v==="")continue;if(kind==="text"){if(typeof v!=="string"||v.length>200)throw fail(400,"입력이 너무 길거나 형식이 다릅니다.");e[id]=v}else e[id]=num(v)}return Object.keys(e).length?{extra:e}:{}};
  out.products=m.products.map(p=>{if(!ID.test(p?.id||"")||typeof p.name!=="string"||p.name.length>120)throw fail(400,"상품 형식이 올바르지 않습니다.");return {id:p.id,name:p.name.trim(),price:num(p.price),count:num(p.count),margin:num(p.margin),conversion:num(p.conversion),hours:num(p.hours),...extra(p.extra)}});return out
}
// Same content with keys in another order counts as the same item, so an AI rewriting the file is not a conflict by itself.
const same=(a,b)=>JSON.stringify(sort(a))===JSON.stringify(sort(b));
const sort=v=>Array.isArray(v)?v.map(sort):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])])):v;
const b64=text=>{let s="";const b=new TextEncoder().encode(text);for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));return btoa(s)};
const text=b=>new TextDecoder().decode(Uint8Array.from(atob(b.replace(/\s/g,"")),c=>c.charCodeAt(0)));
async function github(env,method,path,data,allow=[]){
  let res;try{res=await fetch("https://api.github.com/repos/"+REPO+path,{method,redirect:"manual",signal:AbortSignal.timeout(10000),...(data?{body:JSON.stringify(data)}:{}),
   headers:{Authorization:"Bearer "+env.BRIEFING_TOKEN,Accept:"application/vnd.github+json","Content-Type":"application/json","User-Agent":"life-roadmap","X-GitHub-Api-Version":"2022-11-28"}})}catch{throw fail(502,"GitHub에 연결하지 못했습니다.")}
  if(!res.ok&&!allow.includes(res.status))throw fail(502,res.status===401?"GitHub 열쇠가 만료되었거나 올바르지 않습니다.":"GitHub에서 자료를 가져오지 못했습니다. ("+res.status+")");
  return {status:res.status,data:res.ok?await res.json():null}
}
async function read(env){
  const r=await github(env,"GET","/contents/"+FILE+"?ref="+encodeURIComponent(BRANCH),null,[404]);
  if(r.status===404)throw fail(404,"ai-team 저장소에 시장 자료가 아직 없습니다.");
  let data;try{data=JSON.parse(text(r.data.content))}catch{throw fail(422,"시장 자료 파일의 형식이 깨졌습니다. AI에게 market.json을 고쳐 달라고 해 주세요.")}
  if(data)data.posts??=[];
  if(!data||LISTS.some(k=>!Array.isArray(data[k]))||!Array.isArray(data.history)||!data.money)throw fail(422,"시장 자료 파일의 형식이 깨졌습니다. AI에게 market.json을 고쳐 달라고 해 주세요.");
  return {data,sha:r.data.sha}
}
function apply(data,changes,today){
  for(const c of changes){
    if(c.list==="money"){if(!same(c.base,data.money))throw fail(409,"AI나 다른 화면에서 먼저 고친 내용이 있습니다.");data.money=cleanMoney(c.value);continue}
    if(!LISTS.includes(c.list)||!ID.test(c.id||""))throw fail(400,"형식이 올바르지 않습니다.");
    const rows=data[c.list],i=rows.findIndex(x=>x.id===c.id),old=i<0?null:rows[i];
    if(!same(c.base??null,old))throw fail(409,"AI나 다른 화면에서 먼저 고친 내용이 있습니다.");
    if(c.value===null){if(i>=0)rows.splice(i,1);continue}
    const next=clean(c.list,{...c.value,id:c.id});if(i<0)rows.push(next);else rows[i]=next;
    if(c.list==="competitors"&&(next.followers!=null||next.medianViews!=null)&&(!old||old.followers!==next.followers||old.medianViews!==next.medianViews)){
      data.history=data.history.filter(h=>!(h.id===c.id&&h.date===today));data.history.push({date:today,id:c.id,followers:next.followers,medianViews:next.medianViews});
    }
  }
  if(data.competitors.length>300||data.ideas.length>300||data.posts.length>1000)throw fail(413,"항목이 너무 많습니다.");
}
// How the AI team is built and where it stands. The AIs keep team.json; job results are read from the files themselves:
// on main the owner has accepted it, on a claude/ branch it is waiting for review or approval.
async function team(env){
  const r=await github(env,"GET","/contents/team.json?ref="+encodeURIComponent(BRANCH),null,[404]);if(r.status===404)throw fail(404,"ai-team 저장소에 AI 팀 현황이 아직 없습니다.");
  let data;try{data=JSON.parse(text(r.data.content))}catch{throw fail(422,"AI 팀 현황 파일의 형식이 깨졌습니다. AI에게 team.json을 고쳐 달라고 해 주세요.")}
  if(!data||!Array.isArray(data.stages)||!Array.isArray(data.jobs))throw fail(422,"AI 팀 현황 파일의 형식이 깨졌습니다. AI에게 team.json을 고쳐 달라고 해 주세요.");
  const results={};
  try{
    const files=async ref=>new Set(((await github(env,"GET","/git/trees/"+encodeURIComponent(ref)+"?recursive=1",null,[404])).data?.tree||[]).map(f=>f.path));
    const heads=((await github(env,"GET","/git/matching-refs/heads/claude/",null,[404])).data||[]).map(x=>x.ref.slice(11)).filter(x=>x!==BRANCH).slice(-25);
    const [main,...rest]=await Promise.all([files("main"),...heads.map(files)]);
    for(const j of data.jobs)results[j.id]=main.has(j.file)?"완료":rest.some(b=>b.has(j.file))?"결과 도착":"";
  }catch{}
  return {...data,results}
}
// What the AI team finished, by day in Korea, for the calendar's record of what was done: the first line of each commit the AIs made.
async function done(env){
  const since=new Date(Date.now()-60*864e5).toISOString(),days={},seen=new Set();
  const lists=await Promise.all([BRANCH,"main"].map(ref=>github(env,"GET","/commits?per_page=100&since="+since+"&sha="+encodeURIComponent(ref),null,[404,409])));
  for(const c of lists.flatMap(r=>r.data||[])){
    const lines=String(c.commit?.message||"").split("\n").map(x=>x.trim()).filter(Boolean),merged=/^Merge (pull request|branch)/.test(lines[0]||""),title=(merged?lines[1]:lines[0]||"")||"",at=c.commit?.committer?.date||"";
    // The owner's own edits from the roadmap are not the team's work.
    if(!title||/^Merge /.test(title)||/ · 로드맵$/.test(title)||!Number.isFinite(Date.parse(at))||seen.has(title+at))continue;seen.add(title+at);
    (days[new Date(Date.parse(at)+324e5).toISOString().slice(0,10)]??=[]).push({at,title:title.slice(0,200)});
  }
  for(const l of Object.values(days))l.sort((a,b)=>a.at.localeCompare(b.at));return {days}
}
// Step plans an AI wrote for the roadmap. The roadmap takes each one once; nothing is written back here.
async function steps(env){
  const r=await github(env,"GET","/contents/steps.json?ref="+encodeURIComponent(BRANCH),null,[404]);if(r.status===404)return {plans:[]};
  let data;try{data=JSON.parse(text(r.data.content))}catch{return {plans:[]}}
  return {plans:(Array.isArray(data?.plans)?data.plans:[]).slice(-20)}
}
async function route(request,env,url){
  const method=request.method;
  if(url.pathname==="/market"){if(!["GET","HEAD"].includes(method))throw fail(405,"허용되지 않은 요청입니다.");return new Response(page,{headers:{"Content-Type":"text/html; charset=utf-8","Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff","X-Frame-Options":"SAMEORIGIN"}})}
  if(url.pathname!=="/api/market"&&url.pathname!=="/api/team"&&url.pathname!=="/api/steps")throw fail(404,"없는 주소입니다.");
  if(method!=="GET"&&(request.headers.get("Origin")!==url.origin||!request.headers.get("Content-Type")?.startsWith("application/json")))throw fail(403,"허용되지 않은 요청입니다.");
  if(!env.BRIEFING_TOKEN)throw fail(503,"GitHub 열쇠가 등록되어 있지 않습니다.");
  if(url.pathname==="/api/team"){if(method!=="GET")throw fail(405,"허용되지 않은 요청입니다.");return json(url.searchParams.get("done")==="1"?await done(env):await team(env))}
  if(url.pathname==="/api/steps"){if(method!=="GET")throw fail(405,"허용되지 않은 요청입니다.");return json(await steps(env))}
  if(method==="GET")return json(await read(env));
  if(method!=="POST")throw fail(405,"허용되지 않은 요청입니다.");
  const raw=await request.arrayBuffer();if(raw.byteLength>MAX)throw fail(413,"내용이 너무 큽니다.");
  let input;try{input=JSON.parse(new TextDecoder().decode(raw))}catch{throw fail(400,"형식이 올바르지 않습니다.")}
  if(!Array.isArray(input?.changes)||!input.changes.length||input.changes.length>50)throw fail(400,"저장할 내용이 없습니다.");
  // Another writer between the read and the write is retried; a change to the same item is reported instead of overwritten.
  for(let n=0;n<4;n++){
    const {data,sha}=await read(env),now=new Date(),today=new Date(now.getTime()+32400000).toISOString().slice(0,10);
    try{apply(data,input.changes,today)}catch(e){if(e.status===409)e.extra={data};throw e}
    data.updatedAt=now.toISOString();data.updatedBy="대표님";
    const body=JSON.stringify(data,null,1)+"\n";if(new TextEncoder().encode(body).length>MAX)throw fail(413,"시장 자료가 너무 큽니다.");
    const w=await github(env,"PUT","/contents/"+FILE,{message:"시장 자료 수정 · 로드맵",content:b64(body),sha,branch:BRANCH},[409]);
    if(w.status!==409)return json({data,sha:w.data.content.sha});
  }
  throw fail(409,"다른 곳에서 동시에 고치고 있습니다. 잠시 뒤 다시 시도해 주세요.")
}
export async function market(request,env,url){
  try{return await route(request,env,url)}catch(e){if(url.pathname==="/market")return new Response(e.message,{status:e.status||503});return json({error:e.status?e.message:"시장 자료를 처리하지 못했습니다.",...e.extra},e.status||503)}
}
