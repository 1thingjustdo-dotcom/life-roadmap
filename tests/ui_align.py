"""Everything on one line of a list shares one centre line (within 1px), on the PC and on the phone."""
from lib import *
JS="""([sel,skip])=>{const bad=[];for(const row of document.querySelectorAll(sel)){if(!row.offsetWidth)continue;const r=row.getBoundingClientRect(),st=getComputedStyle(row),pt=parseFloat(st.paddingTop)+parseFloat(st.borderTopWidth),pb=parseFloat(st.paddingBottom)+parseFloat(st.borderBottomWidth),mid=(r.top+pt+r.bottom-pb)/2;
 for(const n of row.querySelectorAll('button,input,select,textarea,svg,.domino-rank,.domino-bottleneck-tag')){if(!n.getClientRects().length||skip&&n.closest(skip))continue;const q=n.getBoundingClientRect(),d=q.top+q.height/2-mid;if(Math.abs(d)>1)bad.push([(n.getAttribute('class')||n.tagName).slice(0,30),+d.toFixed(1)])}}return bad.slice(0,6)}"""
def check(name,sel,skip=''):
    n=pg.evaluate("s=>[...document.querySelectorAll(s)].filter(x=>x.offsetWidth).length",sel); r=pg.evaluate(JS,[sel,skip]); ok(name+' (%d줄)'%n,n>0 and not r,r)
SEED="""()=>{for(const [i,t] of ['짧은 이름','두 줄이 될 만큼 아주 길게 적은 도미노 이름을 넣어서 가운데 맞춤을 확인합니다','셋째'].entries())dominoNew(data,t,'');
 for(const t of ['짧은 꿈','두 줄이 될 만큼 아주 길게 적은 하고 싶은 일을 넣어서 별표와 네모와 글자가 한 줄로 맞는지 확인합니다. 조금 더 길게 적습니다. 화면이 넓어도 두 줄이 되도록 적습니다.','별표','이룸'])bucketAdd(data,t);
 const b=bucketItems(data);bucketMove(data,b[2].id,'star',null);bucketPatch(data,b[3].id,{done:M.today()});idealSetText(data,'a','05~06 기상');checklistWriteRule(data,'c1',{title:'체크 항목',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:1,archived:false});run(()=>{})}"""
pg.goto(O+'/'); pg.wait_for_timeout(1500); pg.evaluate(SEED); pg.wait_for_timeout(400)
check('도미노','.domino-compact','.domino-inline-text'); check('일간 체크리스트','#today-panel .checklist-row'); check('영역 제목 줄','.shell .panel-head,#upper .strategy-heading,#upper .today-tasks-heading,#upper .life-vision-head','.cell-note-marker')
ok('평범한 하루의 1안, 2안과 접기 높이',pg.evaluate("(()=>{const c=q=>{const r=document.querySelector('#road-ideal-day '+q).getBoundingClientRect();return r.top+r.height/2};return Math.abs(c('.ideal-tabs')-c('.section-fold-toggle'))<=1})()"))
pg.evaluate("bucketDoneOpen=true;openBucketList()"); pg.wait_for_timeout(700); check('버킷리스트','.bucket-row'); check('아이디어','.bucket-idea'); pg.evaluate("yearShow({mode:'all'})"); pg.wait_for_timeout(300); check('12개월 탭','.year-seg')
# V5.89: the same for the text itself, on every line of the screen. A box can sit in the middle while its text does not (a stretched field writes from the top).
AUD="""()=>{const out={};const vis=n=>n.getClientRects().length&&getComputedStyle(n).visibility!=='hidden';
const mid=n=>{ // centre of what is seen inside n, one line only
 const t=n.tagName;const r=n.getBoundingClientRect(),cs=getComputedStyle(n);if(!r.height)return null;
 if(t==='TEXTAREA'){if(!n.value&&!n.placeholder)return null;const lh=parseFloat(cs.lineHeight)||15,k=r.height/n.offsetHeight||1;const inner=n.scrollHeight;const g=n.cloneNode();g.value=n.value||'가';g.style.cssText+=';position:absolute!important;visibility:hidden;height:0!important;min-height:0!important;max-height:none!important;field-sizing:fixed!important;width:'+n.offsetWidth+'px!important';n.parentNode.append(g);const h=g.scrollHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom);g.remove();if(h>n.clientHeight+1)return null;if(cs.alignContent.includes('center'))return r.top+parseFloat(cs.borderTopWidth)*k+(n.clientHeight/2+(parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom))/2)*k;return r.top+(parseFloat(cs.borderTopWidth)+parseFloat(cs.paddingTop)+h/2)*k}
 if(['INPUT','SELECT','svg','IMG','BUTTON'].includes(t)){if(t!=='BUTTON')return r.top+r.height/2}
 const R=document.createRange();R.selectNodeContents(n);const rs=[...R.getClientRects()].filter(x=>x.height>2&&x.width>0);if(!rs.length)return null;const a=Math.min(...rs.map(x=>x.top)),b=Math.max(...rs.map(x=>x.bottom));return (a+b)/2};
for(const row of document.querySelectorAll('body *')){if(row.closest('svg')||!vis(row))continue;const cs=getComputedStyle(row);if(!/flex|grid/.test(cs.display)||cs.display.includes('flex')&&cs.flexDirection!=='row')continue;const r=row.getBoundingClientRect();if(r.height<14||r.height>76||r.width<40||r.bottom<0||r.top>innerHeight*3)continue;
 const kids=[...row.children].filter(n=>vis(n)&&!/absolute|fixed/.test(getComputedStyle(n).position)&&n.getBoundingClientRect().width>1);if(kids.length<2)continue;
 // children that share the line
 if(cs.alignItems.includes('baseline'))continue;const line=kids.filter(k=>{const q=k.getBoundingClientRect();return q.top<r.top+r.height/2&&q.bottom>r.top+r.height/2});if(line.length<2)continue;
 const ms=line.map(k=>[k,mid(k)]).filter(x=>x[1]!=null);if(ms.length<2)continue;const s=ms.map(x=>x[1]).sort((a,b)=>a-b),m=s[Math.floor(s.length/2)];
 if(cs.alignItems==='baseline')continue;const c=r.top+parseFloat(cs.borderTopWidth)+(r.height-parseFloat(cs.borderTopWidth)-parseFloat(cs.borderBottomWidth))/2;
 for(const [k,v] of ms){const d=v-m;if(Math.abs(d)>1.6){const key=(row.id||String(row.getAttribute('class')||row.tagName)).slice(0,60)+' > '+String(k.getAttribute('class')||k.tagName).slice(0,45);(out[key]??=[]).push(+d.toFixed(1))}}
 if(Math.abs(m-c)>2.5&&line.length===kids.length){const key='ROW '+(row.id||String(row.getAttribute('class')||row.tagName)).slice(0,70);(out[key]??=[]).push(+(m-c).toFixed(1))}}
for(const n of document.querySelectorAll('button,select,[class*=badge],[class*=pill],[class*=tag],[class*=chip],th,input')){if(n.closest('svg')||!vis(n)||['INPUT','SELECT'].includes(n.tagName))continue;const r=n.getBoundingClientRect();if(r.height<12||r.height>56)continue;const m=mid(n);if(m==null)continue;const d=m-(r.top+r.height/2);if(Math.abs(d)>1.8){const key='BOX '+String(n.getAttribute('class')||n.id||n.getAttribute('aria-label')||n.textContent).slice(0,50)+' in '+String(n.parentNode.getAttribute?.('class')||n.parentNode.id||'').slice(0,40);(out[key]??=[]).push(+d.toFixed(1))}}
return Object.entries(out).map(([k,v])=>k+'  x'+v.length+' '+v.slice(0,4).join(' '))}"""
KNOWN=('life-vision-head','cal-remind-row','remind-device','domino-heading >','cal-event-tiny') # a note marker in the title, a dashed line above the row, a title on two lines, a block smaller than its text
def text(name): pg.wait_for_timeout(350); r=[x for x in pg.evaluate(AUD) if not any(k in x for k in KNOWN)]; ok('글자 가운데: '+name,not r,r)
pg.evaluate("""()=>{$('dialog').open&&$('dialog').close();run(()=>{const t=M.today(),r={category:'',categoryId:'',source:'manual',unit:'check',target:1,archived:false,days:[0,1,2,3,4,5,6]};
 for(const [i,n,d] of [['d1','수익화 핵심 작업','한국어 시험본'],['d2','언어 연습실','듣기 연습은 실전? 유튜브 대본을 가져와서 그거로 연습? 내 생각 말하기는? 내 일상 브이로그, 다른 사람이랑 대화, 특정 질문에 대한 답변 등 여러 말하기 상황'],['d3','정리','분배하기']]){checklistWriteRule(data,i,{...r,title:n,order:5+ +i[1]});checklistSetDetail(data,t,i,d,'daily')}
 weeklyWriteRule(data,'w1',{...r,days:undefined,title:'피아노',unit:'count',target:4,order:1});addUncategorizedToday(data,t,'결과물');scheduleChecklistCalendar(data,'d3',t,540,600,true);scheduleChecklistCalendar(data,'d1',t,960,1040)})}""")
for k,n in (('1','홈'),('3','집중'),('w','주간 캘린더'),('e','월간 캘린더'),('q','하루 캘린더')): pg.keyboard.press(k); text(n); pg.screenshot(path=S+'al-'+k+'.png')
f=pg.locator('#today-panel .checklist-row[data-checklist-id=d3] .checklist-detail'); ok('상세 업무 칸은 줄 높이만큼, 글자는 가운데',f.evaluate("n=>n.offsetHeight>=n.parentNode.clientHeight-8&&getComputedStyle(n).alignContent.includes('center')"))
pg.evaluate("openCalendarItem(data.calendarEvents.find(v=>v.checklistId==='d3').id)"); text('메모 창'); pg.evaluate("closeDetail()"); pg.evaluate("calDialog({start:960,end:990})"); text('새 일정 창'); pg.evaluate("$('dialog').close()")
pg.set_viewport_size({'width':390,'height':844}); pg.reload(); pg.wait_for_timeout(2200); pg.evaluate("setPhoneTab('road')"); pg.wait_for_timeout(300); pg.click('#phone-seg [data-seg=ideal]'); pg.wait_for_timeout(500); check('휴대폰 1안과 2안','#road-ideal-day .ideal-tabs')
finish()
