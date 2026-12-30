"""Weekdays in the weekly checklist (V5.69) and the calendar's record of what was done, which replaces DAILY RECORD (V5.70)."""
from lib import *
pg.goto(O+'/'); pg.wait_for_timeout(1500); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(800); st('?token=TESTKEY')
E="(e=>pg.evaluate(e))"
dow=pg.evaluate("new Date(M.today()+'T12:00:00').getDay()"); wk=pg.evaluate("weeklyStart(M.today())"); names='일월화수목금토'
pg.evaluate("""()=>{for(const [id,title,more] of [['w1','가 연습',{}],['w2','나 모임',{}],['w3','다 읽기',{target:3}],['w4','라 자동',{source:'production',unit:'minutes',target:60}]])weeklyWriteRule(data,id,{title,category:'',source:'manual',unit:'count',target:1,archived:false,...more});
 data.settings.focusMode=true;data.settings.focusStrategy=true;checklistFold.weekly=false;run(()=>{})}"""); pg.wait_for_timeout(600)
R=lambda i:pg.locator('[data-weekly-id=%s]'%i)
ok('한 번 하는 일은 숫자 대신 요일 버튼',R('w1').locator('.checklist-number').count()==0 and R('w1').locator('.week-day-pick').inner_text()=='요일')
ok('여러 번 목표와 자동 항목은 숫자 유지',R('w3').locator('.checklist-number').count()==1 and R('w4').locator('.checklist-number').count()==1 and R('w4').locator('.week-days').count()==0)
R('w1').locator('.week-day-pick').click(); pg.wait_for_timeout(200); M='.weekday-menu '
other=(dow+1)%7
for n in (dow,other): pg.click(M+'[data-day="%d"]'%n); pg.wait_for_timeout(300)
ok('고른 요일이 줄에 보임',sorted(R('w1').locator('.week-day').all_inner_texts())==sorted([names[dow],names[other]]),R('w1').locator('.week-day').all_inner_texts()); pg.screenshot(path=S+'week.png')
pg.mouse.click(400,72); pg.wait_for_timeout(200); ok('밖을 누르면 닫힘',pg.locator('.weekday-menu').count()==0)
day=lambda i,n:R(i).locator('.week-day',has_text=names[n])
ok('오늘 표시','is-today' in day('w1',dow).get_attribute('class'))
day('w1',dow).click(); pg.wait_for_timeout(300); ok('누르면 한 날로 채워짐','is-done' in day('w1',dow).get_attribute('class') and pg.evaluate("weeklyStats(data,M.today()).rows.find(x=>x.id==='w1').actual")==1 and not pg.evaluate("weeklyStats(data,M.today()).rows.find(x=>x.id==='w1').done"))
if other!=1: day('w1',other).click(); pg.wait_for_timeout(300); ok('오지 않은 요일은 안 채워짐','is-done' not in day('w1',other).get_attribute('class') and '아직 오지 않았습니다' in pg.inner_text('#toast'))
pg.evaluate("n=>run(()=>weeklySetWeekdays(data,'w1',M.today(),[n]))",dow); pg.wait_for_timeout(300); ok('고른 요일을 다 하면 성공',pg.evaluate("weeklyStats(data,M.today()).rows.find(x=>x.id==='w1').outcome")=='success')
ok('브리핑에 요일',names[dow]+'✓' in pg.evaluate("aiBriefBuild(data,{scope:'today',intent:'priority',includeNotes:false,includeLifeNotes:false,lifeDays:7})") and '나 모임 (' not in pg.evaluate("aiBriefBuild(data,{scope:'today',intent:'priority',includeNotes:false,includeLifeNotes:false,lifeDays:7})"))
pg.keyboard.press('Control+z'); pg.wait_for_timeout(300); ok('되돌리기',pg.evaluate("weeklyRules(data,M.today()).find(x=>x.id==='w1').weekdays.length")==2)
pg.evaluate("()=>run(()=>weeklySetWeekdays(data,'w1',M.today(),[]))"); pg.wait_for_timeout(200); ok('다 지우면 한 번 하는 일로',pg.evaluate("(x=>!x.weekdays&&x.target===1)(weeklyRules(data,M.today()).find(x=>x.id==='w1'))"))
ok('지난주 규칙은 그대로',pg.evaluate("weeklyRules(data,M.shift(M.today(),-7)).length")==0)
pg.evaluate("weeklyEditDialog('w2')"); pg.wait_for_timeout(200); ok('수정 창에서도 요일',pg.locator('#dialog .weekly-form-days .week-day').count()==7 and not pg.locator('#dialog .strategy-form-row').is_visible()); pg.locator('#dialog .weekly-form-days .week-day',has_text='수').click(); pg.click('#dialog button.primary'); pg.wait_for_timeout(400); ok('수정 창에서 저장',pg.evaluate("weeklyRules(data,M.today()).find(x=>x.id==='w2').weekdays[0]")==3)
pg.evaluate("$('dialog').open&&$('dialog').close()")
# seven days still keep one line; the memo stays, the rest comes with the mouse and moves nothing
pg.evaluate("()=>{run(()=>{weeklySetWeekdays(data,'w1',M.today(),[0,1,2,3,4,5,6]);checklistSetDetail(data,M.today(),'w1','하 길게 적은 상세 업무 내용이 여러 줄이 될 만큼 이어짐','weekly');writeChecklistLinePreference('weekly',1)})}"); pg.wait_for_timeout(400); pg.mouse.move(400,72)
BOX="(()=>{const r=document.querySelector('[data-weekly-id=w1]'),q=r.getBoundingClientRect(),f=s=>{const e=r.querySelector(s),b=e.getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),+getComputedStyle(e).opacity]},d=[...r.querySelectorAll('.week-day')].map(e=>e.getBoundingClientRect());return {line:d.length===7&&d.every(x=>x.top===d[0].top&&x.top>=q.top&&x.bottom<=q.bottom)&&Math.abs(f('.checklist-memo')[1]-d[0].top)<6,h:Math.round(q.height),detail:r.querySelector('.checklist-detail').clientHeight,memo:f('.checklist-memo'),day:f('.week-day'),tools:['.cal-plan-button','.checklist-delete','.week-day-pick'].map(f)}})()"
b0=pg.evaluate(BOX); ok('요일 7개도 한 줄',b0['line'] and b0['detail']<=20,b0); ok('평소에는 메모만',b0['memo'][2]==1 and all(x[2]==0 for x in b0['tools']))
R('w1').locator('.weekly-action-field').hover(); pg.wait_for_timeout(200); b1=pg.evaluate(BOX); ok('마우스를 올리면 시간·삭제·요일이 나오고 자리는 그대로',all(x[2]==1 for x in b1['tools']) and b1['memo']==b0['memo'] and b1['day']==b0['day'] and b1['h']==b0['h'],b1)
R('w1').locator('.week-day-pick').click(); pg.wait_for_timeout(200); ok('나온 단추가 눌림',pg.locator('.weekday-menu').count()==1); pg.mouse.click(400,72); pg.wait_for_timeout(200)
# what was done
pg.evaluate("""n=>{const c=data.categories[0].id,t=M.today();run(()=>{weeklySetWeekdays(data,'w1',t,[n]);weeklySetDay(data,'w1',t,n,true);
 for(const x of ['마 신청서','바 전화'])addUncategorizedToday(data,t,x);M.setExecutionOutcome(data,data.executions.find(e=>M.task(data,e.taskId).title==='마 신청서').id,'success');
 const v=M.calSet(data,{date:t,start:0,end:30,title:'사 병원'});v.doneAt=new Date().toISOString();investSetLog(data,'f1',{date:t,minutes:90,goalId:'',title:'아 집중',source:'manual'});investSetLog(data,'f2',{date:t,minutes:30,goalId:'',title:'사 병원',source:'calendar',eventId:v.id});
 checklistWriteRule(data,'d1',{title:'자 운동',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:1,archived:false});checklistSetOutcome(data,'d1',t,'success');weeklySetOutcome(data,'w2',t,'success');M.note(data,M.shift(t,-3),c,'차 예전에 적은 글')});data.settings.calView='day'}""",dow); pg.wait_for_timeout(300)
ok('홈에 DAILY RECORD 막대 없음',pg.evaluate("(()=>{M.goHome(data.settings);renderAll();return !$('daily-collapsed').offsetHeight&&!$('record-panel').offsetHeight})()")); pg.evaluate("()=>{data.settings.focusMode=true;renderAll()}"); pg.wait_for_timeout(300)
pg.click('#calendar .cal-side button:has-text("한 일")'); pg.wait_for_timeout(900); T=lambda:pg.inner_text('#calendar .log-day')
ok('동그라미로 성공하면 오늘 요일도 채움',pg.evaluate("weeklyDone=>!!(x=>!x.weekdays.includes(weeklyDone)||weeklyMarks(data,weeklyStart(M.today()),'w2')[weeklyDone])(weeklyRules(data,M.today()).find(x=>x.id==='w2'))",dow) and '나 모임' in T()); ok('자동으로 모임',all(x in T() for x in ['마 신청서','사 병원','아 집중','자 운동','가 연습']) and '바 전화' not in T(),T()); ok('일정의 집중 시간은 한 줄로',pg.locator('.log-row',has_text='사 병원').count()==1 and '30분' in pg.locator('.log-row',has_text='사 병원').inner_text()); ok('합계','집중 2시간' in pg.inner_text('.log-sum'),pg.inner_text('.log-sum'))
pg.fill('.log-add-field','00:05 카 통화함'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300); ok('직접 적기와 시간',pg.evaluate("Object.values(data.executionSystem.doneLog[M.today()])[0]")=={'text':'카 통화함','time':5} and '00:05' in pg.locator('.log-row',has_text='카 통화함').inner_text()); ok('이어서 바로 적을 수 있음','log-add-field' in pg.evaluate("document.activeElement.className"))
pg.fill('.log-add-field','타 산책'); pg.click('.log-add button'); pg.wait_for_timeout(300); ok('시간을 안 쓰면 지금 시각',pg.evaluate("Object.values(data.executionSystem.doneLog[M.today()]).find(v=>v.text==='타 산책').time")>=0)
pg.locator('.log-row',has_text='카 통화함').locator('.log-text').click(); pg.wait_for_timeout(200); pg.fill('.log-edit','00:07 카 상담함'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300); ok('고치기','카 상담함' in T() and '카 통화함' not in T())
pg.screenshot(path=S+'log-day.png'); pg.locator('.log-row',has_text='타 산책').locator('.log-remove').click(); pg.wait_for_timeout(300); ok('지우기','타 산책' not in T()); pg.keyboard.press('Control+z'); pg.wait_for_timeout(300); ok('지운 것 되돌리기','타 산책' in T())
pg.locator('.log-row',has_text='마 신청서').locator('.log-text').click(); pg.wait_for_timeout(300); ok('할 일을 누르면 메모',pg.locator('#detail-drawer').is_visible()); pg.evaluate("closeDetail()")
ok('AI 팀이 한 일은 따로',pg.locator('.log-team-head').inner_text().endswith('2개') and '시험 자료 3개' not in T()); pg.click('.log-team-head'); pg.wait_for_timeout(200); ok('펼치면 제목',all(x in T() for x in ['시험 자료 3개 정리','시험 원고 확정']) and '로드맵' not in T())
pg.evaluate("setDate(M.shift(M.today(),-3))"); pg.wait_for_timeout(200); ok('예전 기록도 보임','차 예전에 적은 글' in T()); pg.locator('.log-row .log-text').first.click(); pg.wait_for_timeout(200); pg.fill('.log-edit','차 고친 글'); pg.locator('.log-edit').blur(); pg.wait_for_timeout(300); ok('예전 기록 고치면 원래 자리에',pg.evaluate("Object.values(data.notes[M.shift(M.today(),-3)])").count('차 고친 글')==1)
pg.fill('.log-add-field','지난날 일'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200); ok('지난날은 시각 없이',pg.evaluate("Object.values(data.executionSystem.doneLog[M.shift(M.today(),-3)])[0].time") is None)
pg.evaluate("setDate(M.shift(M.today(),1))"); pg.wait_for_timeout(200); ok('내일은 적을 수 없음',pg.locator('.log-add-field').count()==0); pg.evaluate("setDate(M.today())")
pg.keyboard.press('Escape'); pg.evaluate("calView('week')"); pg.wait_for_timeout(300); ok('주 보기','마 신청서' in pg.inner_text('.log-week') and pg.locator('.log-week-day').count()==7); pg.screenshot(path=S+'log-week.png')
pg.evaluate("calView('month')"); pg.wait_for_timeout(300); ok('월 보기',pg.locator('.log-month-day.is-today .log-count').inner_text().endswith('개')); pg.screenshot(path=S+'log-month.png'); pg.locator('.log-month-day.is-today').click(); pg.wait_for_timeout(300); ok('날을 누르면 하루',pg.locator('.log-day').count()==1)
b4=pg.evaluate("aiBriefBuild(data,{scope:'today',intent:'priority',includeNotes:true,includeLifeNotes:false,lifeDays:7})"); ok('브리핑에 직접 적은 것','카 상담함' in b4 and '차 고친 글' in b4)
pg.click('#calendar .cal-side button:has-text("계획")'); pg.wait_for_timeout(300); ok('계획으로 돌아감',pg.locator('#calendar .cal-grid').count()==1 and pg.locator('#calendar .log-bar').count()==0)
pg.evaluate("cloudCycle()"); ok('서버에 저장',bool(wait(lambda:pg.evaluate("fetch('/api/state').then(r=>r.json()).then(r=>!!r.data.executionSystem.doneLog)")))); pg.reload(); pg.wait_for_timeout(1500); ok('다시 열어도 남음',pg.evaluate("Object.keys(data.executionSystem.doneLog).length")==2)
# phone
c2=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR')
from lib import _route
c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e))); keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage))"); p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); p2.goto(O+'/'); p2.wait_for_timeout(1500)
p2.evaluate("setPhoneTab('record')"); p2.wait_for_timeout(500); ok('휴대폰 한 일 기록','마 신청서' in p2.inner_text('#calendar')); p2.screenshot(path=S+'p-day.png'); ok('휴대폰 가로 넘침 없음',p2.evaluate("document.documentElement.scrollWidth<=innerWidth+1&&$('calendar').querySelector('.log-scroll').scrollWidth<=$('calendar').querySelector('.log-scroll').clientWidth+1"))
p2.evaluate("calView('week')"); p2.wait_for_timeout(300); p2.screenshot(path=S+'p-week.png'); p2.evaluate("calView('month')"); p2.wait_for_timeout(300); p2.screenshot(path=S+'p-month.png'); p2.evaluate("setPhoneTab('calendar')"); p2.wait_for_timeout(300); ok('휴대폰 캘린더는 계획',p2.locator('#calendar .log-bar').count()==0)
p2.evaluate("()=>{run(()=>weeklySetWeekdays(data,'w1',M.today(),[0,1,2,3,4,5,6]));checklistFold.weekly=false;setPhoneTab('today');phoneSeg.today='weeks';paintPhoneSeg();renderAll()}"); p2.wait_for_timeout(600); p2.screenshot(path=S+'p-weekly.png')
ok('휴대폰 요일은 제목 아래 한 줄',p2.evaluate("(()=>{const r=document.querySelector('[data-weekly-id=w1]'),t=r.querySelector('.weekly-action-field').getBoundingClientRect(),d=[...r.querySelectorAll('.week-day')].map(x=>x.getBoundingClientRect()),q=r.getBoundingClientRect();return d.length===7&&t.width>90&&document.querySelector('[data-weekly-id=w3] .weekly-action-field').getBoundingClientRect().width>40&&d.every(x=>x.top>=t.bottom-2&&x.right<=q.right&&x.bottom<=q.bottom&&x.top===d[0].top)})()")); c2.close()
finish()
