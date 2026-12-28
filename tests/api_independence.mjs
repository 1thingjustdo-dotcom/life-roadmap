const U='http://127.0.0.1:'+(process.env.PORT||8799),O='https://life-roadmap.test.workers.dev';let bad=0;const ok=(n,c,x='')=>{console.log(c?'PASS':'FAIL',n,c?'':x);if(!c)bad++};
const call=async(p,b,h={})=>{const r=await fetch(U+'/api/independence/'+p,{method:b?'POST':'GET',headers:{origin:O,'content-type':'application/json',...h},...(b?{body:JSON.stringify(b)}:{})});return [r.status,await r.json()]};
const rec=(name='집 1')=>({version:1,properties:[{id:'p1',name}],budget:[[],[],[]],criteria:[],tasks:[],prefs:{}});let s,j;
for(const who of ['none','other@x.com'])for(const p of ['start','data','history']){[s]=await call(p,null,{'x-who':who});ok('주인이 아니면 거부 '+who+' '+p,s===403)}
{const r=await fetch(U+'/independence',{headers:{'x-who':'none'}});ok('화면도 주인만',r.status===403);const q=await fetch(U+'/independence');const t=await q.text();ok('화면 열림, 다른 사이트에 넣을 수 없음',q.status===200&&t.includes('독립 준비')&&/frame-ancestors 'none'/.test(q.headers.get('content-security-policy')));ok('예전 로그인과 관리 주소 없음',!/dash\.cloudflare|pairing|id="pin"/.test(t))}
[s,j]=await call('start');const k=j.key;ok('열쇠 만들기',s===200&&/^[0-9a-f]{64}$/.test(k));[s,j]=await call('start');ok('열쇠는 그대로',j.key===k);
[s,j]=await call('data');ok('처음은 빈 기록',s===200&&j.v===0&&j.data===null);
[s]=await call('data',{base:0,data:rec()},{origin:'https://evil.com'});ok('다른 사이트의 저장 거부',s===403);
for(const [n,d] of [['형식이 다름',{version:1}],['예산 3칸이 아님',{...rec(),budget:[]}],['없음',null]]){[s]=await call('data',{base:0,data:d});ok('잘못된 기록 거부: '+n,s===400)}
[s]=await call('data',{base:0,data:{...rec(),note:'가'.repeat(600000)}});ok('너무 큰 기록 거부',s===413);
[s,j]=await call('data',{base:0,data:rec()});ok('저장',s===200&&j.v===1);[s,j]=await call('data',{base:1,data:rec('집 2')});ok('다음 버전 저장',j.v===2);
[s]=await call('data',{base:1,data:rec('오래된 화면')});ok('오래된 화면의 덮어쓰기 거부',s===409);[s,j]=await call('data');ok('최신 기록 유지',j.v===2&&j.data.properties[0].name==='집 2');
[s,j]=await call('data?since=2');ok('바뀐 것이 없으면 내용을 보내지 않음',j.v===2&&j.data===null);[s,j]=await call('data?v=1');ok('이전 기록 읽기',j.data.properties[0].name==='집 1');[s,j]=await call('history');ok('이전 기록 목록',j.length===2&&j[0].v===2);
for(let i=2;i<142;i++)await call('data',{base:i,data:rec('집 '+i)});[s,j]=await call('data?v=1');ok('오래된 기록은 정리, 최근 120개 보존',j.data===null);[s,j]=await call('data?v=25');ok('최근 기록은 남음',!!j.data);
{const r=await (await fetch(U+'/api/state')).json();ok('로드맵 기록은 건드리지 않음',r.revision===0)}
console.log(bad?'FAILED '+bad:'ALL PASS');process.exit(bad?1:0);
