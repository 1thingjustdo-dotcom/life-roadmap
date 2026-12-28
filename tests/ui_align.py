"""Everything on one line of a list shares one centre line (within 1px), on the PC and on the phone."""
from lib import *
JS="""([sel,skip])=>{const bad=[];for(const row of document.querySelectorAll(sel)){if(!row.offsetWidth)continue;const r=row.getBoundingClientRect(),st=getComputedStyle(row),pt=parseFloat(st.paddingTop)+parseFloat(st.borderTopWidth),pb=parseFloat(st.paddingBottom)+parseFloat(st.borderBottomWidth),mid=(r.top+pt+r.bottom-pb)/2;
 for(const n of row.querySelectorAll('button,input,select,textarea,svg,.domino-rank,.domino-bottleneck-tag')){if(!n.getClientRects().length||skip&&n.closest(skip))continue;const q=n.getBoundingClientRect(),d=q.top+q.height/2-mid;if(Math.abs(d)>1)bad.push([(n.getAttribute('class')||n.tagName).slice(0,30),+d.toFixed(1)])}}return bad.slice(0,6)}"""
def check(name,sel,skip=''):
    n=pg.evaluate("s=>[...document.querySelectorAll(s)].filter(x=>x.offsetWidth).length",sel); r=pg.evaluate(JS,[sel,skip]); ok(name+' (%d줄)'%n,n>0 and not r,r)
SEED="""()=>{for(const [i,t] of ['짧은 이름','두 줄이 될 만큼 아주 길게 적은 도미노 이름을 넣어서 가운데 맞춤을 확인합니다','셋째'].entries())dominoNew(data,t,'');
 for(const t of ['짧은 꿈','두 줄이 될 만큼 아주 길게 적은 하고 싶은 일을 넣어서 별표와 네모와 글자가 한 줄로 맞는지 확인합니다. 조금 더 길게 적습니다. 화면이 넓어도 두 줄이 되도록 적습니다.','별표','이룸'])bucketAdd(data,t);
 const b=bucketItems(data);bucketMove(data,b[2].id,'star',null);bucketPatch(data,b[3].id,{done:M.today()});idealSet(data,'i1','a','05~06','기상');idealSet(data,'i2','a','','시간이 없는 줄');checklistWriteRule(data,'c1',{title:'체크 항목',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:1,archived:false});run(()=>{})}"""
pg.goto(O+'/'); pg.wait_for_timeout(1500); pg.evaluate(SEED); pg.wait_for_timeout(400)
check('도미노','.domino-compact','.domino-inline-text'); check('평범한 하루','.ideal-row'); check('일간 체크리스트','#today-panel .checklist-row'); check('영역 제목 줄','.shell .panel-head,#upper .strategy-heading,#upper .today-tasks-heading,#upper .life-vision-head','.cell-note-marker')
ok('평범한 하루의 1안, 2안과 접기 높이',pg.evaluate("(()=>{const c=q=>{const r=document.querySelector('#road-ideal-day '+q).getBoundingClientRect();return r.top+r.height/2};return Math.abs(c('.ideal-tabs')-c('.section-fold-toggle'))<=1})()"))
pg.evaluate("bucketDoneOpen=true;openBucketList()"); pg.wait_for_timeout(700); check('버킷리스트','.bucket-row'); check('아이디어','.bucket-idea'); pg.evaluate("yearShow({mode:'all'})"); pg.wait_for_timeout(300); check('12개월 탭','.year-seg')
pg.set_viewport_size({'width':390,'height':844}); pg.reload(); pg.wait_for_timeout(2200); pg.evaluate("setPhoneTab('road')"); pg.wait_for_timeout(300); pg.click('#phone-seg [data-seg=ideal]'); pg.wait_for_timeout(500); check('휴대폰 평범한 하루','.ideal-row')
finish()
