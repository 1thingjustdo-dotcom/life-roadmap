const U='http://127.0.0.1:'+(process.env.PORT||8799),O='https://life-roadmap.test.workers.dev';let bad=0;const ok=(n,c,x='')=>{console.log(c?'PASS':'FAIL',n,c?'':x);if(!c)bad++};
const call=async(m,b,h={})=>{const r=await fetch(U+'/api/market',{method:m,headers:{origin:O,'content-type':'application/json',...h},...(b?{body:JSON.stringify(b)}:{})});return [r.status,await r.json()]};
const st=async(q='')=>(await fetch(U+'/__set'+q)).json();let s,j;
[s]=await call('GET',null,{'x-who':'none'});ok('로그인 없으면 거부',s===403);[s]=await call('GET',null,{'x-who':'other@x.com'});ok('다른 사람 거부',s===403);
[s,j]=await call('GET');ok('열쇠 없으면 안내',s===503,JSON.stringify(j));await st('?token=TESTKEY');
[s,j]=await call('GET');ok('자료 읽기',s===200&&j.data.competitors.length===22);const c=j.data.competitors[1];
[s]=await call('POST',{changes:[{list:'competitors',id:c.id,base:c,value:c}]},{origin:'https://evil.com'});ok('다른 사이트 요청 거부',s===403);
[s,j]=await call('POST',{changes:[{list:'competitors',id:c.id,base:c,value:{...c,followers:150000,learn:'한글 수정 ✓'}}]});ok('수정 저장',s===200&&j.data.competitors[1].followers===150000&&j.data.updatedBy==='대표님',JSON.stringify(j).slice(0,200));
ok('변화 기록 자동 추가 (하루 1줄)',j.data.history.filter(h=>h.id===c.id).length===1||j.data.history.filter(h=>h.id===c.id).at(-1).followers===150000);ok('다른 항목 그대로',JSON.stringify(j.data.competitors[2])===JSON.stringify((await st()).market.competitors[2])&&j.data.ideas.length===8);
[s,j]=await call('POST',{changes:[{list:'competitors',id:c.id,base:c,value:c}]});ok('오래된 화면의 덮어쓰기 거부',s===409&&!!j.data);
await st('?race=2');const x=j.data.competitors[5];[s,j]=await call('POST',{changes:[{list:'competitors',id:x.id,base:x,value:{...x,grade:'참고'}}]});ok('동시에 AI가 다른 항목을 고쳐도 둘 다 보존',s===200&&j.data.competitors[5].grade==='참고'&&j.data.competitors[3].learn==='AI가 방금 고침',s);
[s,j]=await call('POST',{changes:[{list:'ideas',id:'new1',base:null,value:{title:'새 생각',verdict:'후보'}}]});ok('추가',s===200&&j.data.ideas.length===9);const nw=j.data.ideas.at(-1);
[s,j]=await call('POST',{changes:[{list:'ideas',id:'new1',base:nw,value:null}]});ok('삭제',s===200&&j.data.ideas.length===8);
for(const v of [{...x,url:'javascript:alert(1)'},{...x,followers:-1},{...x,started:'작년'},{...x,name:''},{...x,name:'a'.repeat(300)}]){[s]=await call('POST',{changes:[{list:'competitors',id:'zz',base:null,value:v}]});ok('잘못된 값 거부',s===400,s)}
const m=j.data.money;[s,j]=await call('POST',{changes:[{list:'money',base:m,value:{...m,posts:3}}]});ok('수익 숫자 저장',s===200&&j.data.money.posts===3);
await st('?mode=401');[s,j]=await call('GET');ok('열쇠 만료 안내',s===502&&/만료/.test(j.error));await st('?mode=ok&nofile=1');[s,j]=await call('GET');ok('자료 없음 안내',s===404);await st('?nofile=0');
const r=await fetch(U+'/market');ok('화면 열기',r.status===200&&r.headers.get('x-frame-options')==='SAMEORIGIN');console.log(bad?'FAILED '+bad:'ALL PASS');
process.exit(bad?1:0);
