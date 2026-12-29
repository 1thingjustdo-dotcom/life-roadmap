const U='http://127.0.0.1:'+(process.env.PORT||8799),O='https://life-roadmap.test.workers.dev';let bad=0;const ok=(n,c,x='')=>{console.log(c?'PASS':'FAIL',n,c?'':x);if(!c)bad++};
const call=async(m,b,h={})=>{const r=await fetch(U+'/api/found',{method:m,headers:{origin:O,'content-type':'application/json',...h},...(b?{body:JSON.stringify(b)}:{})});return [r.status,await r.json()]};
const st=async(q='')=>(await fetch(U+'/__set'+q)).json();let s,j,g;
[s]=await call('GET',null,{'x-who':'none'});ok('로그인 없으면 거부',s===403);[s]=await call('GET',null,{'x-who':'other@x.com'});ok('다른 사람 거부',s===403);
g=await st('?cron=3');ok('열쇠가 없으면 새벽에도 아무 일도 안 함',g.yt.length===0&&!g.found);[s,j]=await call('GET');ok('열쇠 없음 표시',s===200&&j.ready===false&&j.videos.length===0);[s,j]=await call('POST',{action:'step'});ok('열쇠 없으면 직접 찾기도 안 함',s===503&&/열쇠/.test(j.error));
await st('?yt=YTTEST&token=TESTKEY');[s]=await call('POST',{action:'step'},{origin:'https://evil.com'});ok('다른 사이트 요청 거부',s===403);
g=await st('?cron=1');[s,j]=await call('GET');ok('한 번에 검색어 하나',j.run.done===1&&!j.run.finished&&g.yt.filter(x=>x[0]==='search').length===3,JSON.stringify(j.run));
g=await st('?cron=23');[s,j]=await call('GET');g=await st();ok('검수 전에는 하나도 보이거나 등록되지 않음',j.videos.length===0&&j.channels.length===0&&j.waiting>50,[j.videos.length,j.waiting]+'');ok('검수할 목록을 AI 팀에 보냄',g.queue.videos.length===j.waiting&&g.queue.videos.every(v=>v.id&&v.title&&v.channelId&&v.url)&&!JSON.stringify(g.queue).includes('views'));
const bad1=g.queue.videos[0];g=await st('?review='+bad1.id+'&cron=1');[s,j]=await call('GET');ok('엉뚱하다고 판단한 영상은 빠짐',j.videos.length>50&&!j.videos.some(v=>v.id===bad1.id)&&j.removed===1,[j.videos.length,j.removed]+'');
{const a=(await st()).sent;await call('GET');await call('GET');ok('달라진 것이 없으면 다시 보내지 않음',(await st()).sent===a)}
{let k=0;while(j.waiting&&k++<6){await st('?review='+bad1.id+'&cron=1');[,j]=await call('GET')}ok('빈자리에 올라온 것까지 검수하면 끝남',j.waiting===0,j.waiting)}
g=await st();const n=g.yt.filter(x=>x[0]==='search').length;
ok('새벽 두 시간 안에 끝나고 더 부르지 않음',j.run.finished&&j.run.done===j.run.total&&n===j.run.total*3,JSON.stringify(j.run)+n);ok('하루 검색 100번 한도의 절반 아래',n<50,n);
const w=[...new Set(g.yt.filter(x=>x[3]).map(x=>x[3]))];ok('일본어와 영어 검색어 수가 같음',w.filter(x=>/[a-z]/i.test(x)).length*2===w.length,w);
ok('열쇠는 머리말로만 보내고 주소에 없음',g.yt.every(x=>x[1]&&!x[2]));ok('무료 요금제 저장소 한도 안 (한 번에 50개)',g.stmts<=50,g.stmts);
ok('쇼츠와 긴 영상이 따로',['쇼츠','긴 영상'].every(k=>j.videos.some(v=>v.kind===k))&&g.found.lists.length===12&&g.found.lists.every(l=>l.videos.length<=5&&l.videos.every(v=>(l.kind==='쇼츠')===v.url.includes('/shorts/'))),g.found.lists.length);
ok('조회수순',g.found.lists.every(l=>l.videos.every((v,i,a)=>!i||a[i-1].views>=v.views)));ok('작은 채널 기준은 구독자 1만 미만',g.found.lists.filter(l=>/작은/.test(l.pick)).every(l=>l.videos.every(v=>v.subscribers<10000)));
ok('한국어를 가르치지 않는 영상은 뺌',!j.videos.some(v=>/英語|English/.test(v.title)));ok('순위에 든 채널만 등록',j.channels.length>0&&j.channels.every(c=>c.why&&g.found.lists.some(l=>l.videos.some(v=>v.channelUrl===c.url))),j.channels.length);
ok('구독자 비공개는 빈칸',j.videos.filter(v=>v.channel.endsWith('0007')).every(v=>v.subs===null));
ok('프로필 사진: 찾은 채널과 이미 있던 채널',Object.keys(j.faces).some(k=>k.startsWith('youtube.com/@fake'))&&j.faces['youtube.com/@fixture-r1']?.startsWith('https://yt3.')&&j.faces['youtube.com/@fixture-r7']===undefined&&Object.values(j.faces).every(u=>u.startsWith('https://yt3.')),JSON.stringify(j.faces).slice(0,300));
const c=j.channels[0];[s]=await call('POST',{action:'hide',id:c.id,hidden:true});[,j]=await call('GET');ok('목록에서 빼면 영상도 사라짐',s===200&&j.channels.find(x=>x.id===c.id).hidden===1&&!j.videos.some(v=>v.channel===c.id));[s]=await call('POST',{action:'hide',id:c.id,hidden:false});[,j]=await call('GET');ok('되돌리기',j.videos.some(v=>v.channel===c.id));
for(const b of [{action:'x'},{action:'hide',id:"' OR 1"},null]){[s]=await call('POST',b||undefined);ok('잘못된 요청 거부',s===400,s)}
await st('?days=1&ytmode=quota&cron=2');[,j]=await call('GET');ok('한도가 다 차면 이유를 보이고 어제 목록은 유지',/한도/.test(j.run.error)&&j.run.done===0&&j.videos.length>0,JSON.stringify(j.run));
await st('?ytmode=key&cron=1');[,j]=await call('GET');ok('열쇠가 틀리면 이유 표시',/열쇠/.test(j.run.error));await st('?ytmode=ok&cron=24');[,j]=await call('GET');ok('풀리면 이어서 끝까지',j.run.finished&&!j.run.error,JSON.stringify(j.run));
await st('?days=31&ytmode=quota');await st('?ytmode=ok&cron=24');g=await st();[,j]=await call('GET');ok('30일 지난 숫자는 남지 않음',j.videos.length>0&&j.run.finished);
ok('우편함이 없어도 그대로 됨',j.inbox===null&&!g.inbox);await st('?mail=');[,j]=await call('GET');ok('우편함 주소는 로그인한 화면에만',/^https:\/\/roadmap-inbox\.[\w.-]+\/in\/a{32}$/.test(j.inbox?.url)&&j.inbox.last===null,JSON.stringify(j.inbox));await st('?mail='+encodeURIComponent('릴스 https://www.instagram.com/reel/x/')+'&cron=1');g=await st();ok('뮤즈 글이 검수할 곳으로 감',g.inbox.items.length===1&&/reel/.test(g.inbox.items[0].body)&&!JSON.stringify(g.found).includes('aaaaaaaa'),JSON.stringify(g.inbox).slice(0,200));
{const q=g.queue;await st('?dbdown=1&mail='+encodeURIComponent('저장소가 멈춘 날의 글')+'&cron=1');g=await st('?dbdown=0');ok('저장소 하루 한도가 차도 뮤즈 글은 전달되고 유튜브 목록은 그대로',/멈춘 날/.test(g.inbox.items[0].body)&&JSON.stringify(g.queue)===JSON.stringify(q)&&g.found.lists.length===12)}
{await call('GET');g=await st();ok('화면을 열 때 저장소를 조금만 읽음',g.getStmts<=16,g.getStmts);const src=(await import('node:fs')).readFileSync(new URL('../cloudflare/finder.mjs',import.meta.url),'utf8');ok('검수 결과를 저장소에서 영상마다 다시 훑지 않음',!/json_each\([^)]*\) j|JOIN json_each/.test(src))}
await st('?review=down');[,j]=await call('GET');ok('검수 자료를 못 읽으면 지난 검수로 보여 줌',j.videos.length>0);
{await st('?review=none');await st('?review=all');[,j]=await call('GET');let k=0;while(j.waiting&&k++<6){await st('?review=all');[,j]=await call('GET')}const c=j.channels[0];await st('?review='+c?.id);[,j]=await call('GET');ok('엉뚱한 채널은 등록에서 저절로 빠짐',c&&!j.channels.some(x=>x.id===c.id),c?.id)}
{await st('?cost=4000');let k=0;for(;k<40;k++){[s,j]=await call('GET');if(s!==200)break}ok('하루 몫을 다 쓰면 스스로 쉼',s===503&&/쉬고/.test(j.error)&&k<5,[s,k,j.error]+'');g=await st('?cost=1&cron=1');const a=g.yt.length;ok('쉬는 동안 새벽 찾기도 멈춤',(await st('?cron=2')).yt.length===a);const w=await fetch(U+'/api/state',{headers:{origin:O}});ok('그동안 로드맵 저장소는 그대로 됨',w.status===200,w.status);await st('?mail='+encodeURIComponent('쉬는 날의 글')+'&cron=1');g=await st();ok('쉬는 동안에도 뮤즈 글은 전달',/쉬는 날/.test(g.inbox.items[0].body))}
const {audience,JP,EN,WORDS}=await import('../cloudflare/finder.mjs'),a=(title,l,channelTitle='')=>audience({snippet:{title,channelTitle,defaultAudioLanguage:l}});
ok('대상 구분',a('韓国語フレーズ100')===JP&&a('Learn Korean phrases','en')===EN&&a('英語フレーズ')===null&&a('Korean street food tour','en')===null&&a('Belajar korean words','id')===null&&a('Học tiếng Hàn korean words')===null&&a('旅行会話','ja','韓国語チャンネル')===JP);
ok('검색어는 두 대상이 6개씩',WORDS.filter(x=>x[1]===JP).length===6&&WORDS.filter(x=>x[1]===EN).length===6);
console.log(bad?'FAILED '+bad:'ALL PASS');process.exit(bad?1:0);
