// Local copy of the site for tests: the real Worker with an in-memory database, a test login and a stand-in for GitHub. No network, no real data.
import {registerHooks} from 'node:module';import http from 'node:http';import fs from 'node:fs';import {DatabaseSync} from 'node:sqlite';
registerHooks({load(u,c,n){return u.endsWith('.html')?{format:'module',shortCircuit:true,source:'export default '+JSON.stringify(fs.readFileSync(new URL(u),'utf8'))}:n(u,c)}});
const ROOT=process.env.ROOT||new URL('..',import.meta.url).pathname,FIX=new URL('fixtures/',import.meta.url).pathname,PORT=+(process.env.PORT||8799),ORIGIN='https://life-roadmap.test.workers.dev';
const db=new DatabaseSync(':memory:');db.exec(fs.readFileSync(ROOT+'cloudflare/schema.sql','utf8'));
const stmt=(q,a=[])=>({q,a,bind:(...v)=>stmt(q,v.map(x=>x instanceof ArrayBuffer?new Uint8Array(x):x)),first:async()=>db.prepare(q).get(...a)??null,all:async()=>({results:db.prepare(q).all(...a)}),run:async()=>db.prepare(q).run(...a)});
const DB={prepare:q=>stmt(q),batch:async l=>{const o=[];for(const s of l)o.push({results:/^\s*(SELECT|WITH)/i.test(s.q)?db.prepare(s.q).all(...s.a):(db.prepare(s.q).run(...s.a),[])});return o}};
const key=await crypto.subtle.generateKey({name:'RSASSA-PKCS1-v1_5',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'},true,['sign','verify']);
const jwk={...await crypto.subtle.exportKey('jwk',key.publicKey),kid:'k1'};const b64=x=>Buffer.from(x).toString('base64url');
async function jwt(email){const h=b64(JSON.stringify({alg:'RS256',kid:'k1'})),p=b64(JSON.stringify({iss:'https://t.cloudflareaccess.com',aud:['aud'],exp:Date.now()/1000+9999,email}));return h+'.'+p+'.'+b64(await crypto.subtle.sign('RSASSA-PKCS1-v1_5',key.privateKey,new TextEncoder().encode(h+'.'+p)))}
// Stand-in for GitHub's Git data API
const gh={mode:'ok',ref:null,trees:{},commits:{},log:[]};let n=0;
globalThis.fetch=async(u,o={})=>{u=String(u);
  if(u.endsWith('/cdn-cgi/access/certs'))return Response.json({keys:[jwk]});
  if(!u.startsWith('https://api.github.com/'))return new Response('',{status:500});
  const p=u.replace('https://api.github.com/repos/1thingjustdo-dotcom/ai-team',''),b=o.body?JSON.parse(o.body):{};gh.log.push([o.method,p,o.headers.Authorization==='Bearer TESTKEY',!!o.headers['User-Agent']]);
  if(gh.mode==='401')return new Response('{}',{status:401});if(gh.mode==='down')throw Error('net');
  const head={headers:{'github-authentication-token-expiration':'2027-03-27 00:00:00 UTC'}};
  if(p.startsWith('/contents/market.json')){const J=x=>Buffer.from(x,'utf8').toString('base64');gh.m??={sha:'m1',text:fs.readFileSync(FIX+'market.json','utf8')};
    if(o.method==='GET'){if(gh.nofile)return new Response('{}',{status:404});return Response.json({sha:gh.m.sha,content:J(gh.m.text).replace(/(.{60})/g,'$1\n')})}
    if(gh.race>0){gh.race--;const d=JSON.parse(gh.m.text);d.competitors[3].learn='AI가 방금 고침';gh.m={sha:'m'+ ++n,text:JSON.stringify(d)}}
    if(b.branch!=='claude/market')return new Response('{}',{status:422});if(b.sha!==gh.m.sha)return new Response('{}',{status:409});gh.m={sha:'m'+ ++n,text:Buffer.from(b.content,'base64').toString('utf8')};return Response.json({content:{sha:gh.m.sha}})}
  if(p.startsWith('/contents/team.json')){if(gh.noteam)return new Response('{}',{status:404});return Response.json({sha:'t1',content:fs.readFileSync(FIX+'team.json').toString('base64')})}
  if(p.startsWith('/git/matching-refs/heads/claude/'))return Response.json(['claude/market','claude/x1'].map(b=>({ref:'refs/heads/'+b})));
  if(o.method==='GET'&&p.startsWith('/git/trees/'))return Response.json({tree:(p.includes('/main')?(gh.main||[]):(gh.side||[])).map(path=>({path}))});
  if(p==='/git/trees'){const sha='t'+ ++n;gh.trees[sha]=b.tree;return Response.json({sha},{status:201,...head})}
  if(p==='/git/commits'){const sha='c'+ ++n;gh.commits[sha]=b;return Response.json({sha},{status:201})}
  if(p.startsWith('/git/refs/heads/')&&o.method==='PATCH'){if(!gh.ref)return new Response('{}',{status:422});gh.ref=b.sha;return Response.json({})}
  if(p==='/git/refs'){gh.ref=b.sha;return Response.json({},{status:201})}return new Response('{}',{status:404})};
const worker=(await import(ROOT+'cloudflare/worker.mjs')).default;
const env={DB,ACCESS_TEAM_DOMAIN:'t.cloudflareaccess.com',ACCESS_AUD:'aud',OWNER_EMAIL:'me@x.com',ASSETS:{fetch:async()=>new Response(fs.readFileSync(process.env.PAGE||ROOT+'index.html'),{headers:{'Content-Type':'text/html; charset=utf-8'}})}};
http.createServer(async(q,s)=>{const c=[];for await(const x of q)c.push(x);const body=Buffer.concat(c);
  if(q.url.startsWith('/__')){const u=new URL(q.url,ORIGIN);if(u.pathname==='/__set'){for(const [k,v] of u.searchParams)if(k==='token')v?env.BRIEFING_TOKEN=v:delete env.BRIEFING_TOKEN;else if(k==='race')gh.race=+v;else if(k==='main')gh.main=v.split(',');else if(k==='side')gh.side=v.split(',');else if(k==='noteam')gh.noteam=v==='1';else if(k==='nofile')gh.nofile=v==='1';else if(k==='ai'){const d=JSON.parse(gh.m.text);d.competitors.find(x=>x.id===v).caution='AI가 고친 주의점';gh.m={sha:'m'+ ++n,text:JSON.stringify(d)}}else gh.mode=v}
    const t=gh.ref&&gh.trees[gh.commits[gh.ref].tree];s.setHeader('Content-Type','application/json');return s.end(JSON.stringify({market:gh.m&&JSON.parse(gh.m.text),files:t?Object.fromEntries(t.map(f=>[f.path,f.content])):null,parents:gh.ref&&gh.commits[gh.ref].parents,message:gh.ref&&gh.commits[gh.ref].message,log:gh.log,sync:(()=>{try{return db.prepare('SELECT * FROM briefing_sync').get()}catch{return null}})(),rev:db.prepare('SELECT revision FROM state').get()?.revision}))}
  const h=new Headers();for(const [k,v] of Object.entries(q.headers))if(!['host','connection','transfer-encoding'].includes(k))h.set(k,v);
  if(q.headers['x-who']!=='none')h.set('Cf-Access-Jwt-Assertion',await jwt(q.headers['x-who']||'me@x.com'));
  const r=await worker.fetch(new Request(ORIGIN+q.url,{method:q.method,headers:h,...(['GET','HEAD'].includes(q.method)?{}:{body})}),env);
  s.writeHead(r.status,Object.fromEntries(r.headers));s.end(Buffer.from(await r.arrayBuffer()))}).listen(PORT,()=>console.log('up'));
