"""One memo window for TODAY, the calendar and the to-do bank, with the time inside it, and the icons that move an item."""
from lib import *
D='#detail-drawer '; W=D+'.detail-time '
TD=lambda t:pg.locator('#today .today-task-row',has_text=t); BK=lambda t:pg.locator('#bank .bankrow',has_text=t)
ev=lambda t:pg.evaluate("t=>{const v=data.calendarEvents.find(v=>calTitle(v)===t);return v?[v.date,v.start,v.end,!!v.allDay,v.routineId||'']:null}",t)
lab=lambda n:pg.locator(W+'[aria-label="%s"]'%n); shut=lambda:(pg.evaluate("closeDetail()"),pg.wait_for_timeout(150)); 
def press(t):
    q=pg.locator(W+'button',has_text=t).first
    if not q.is_visible(): pg.locator(W+'.when-more').click()
    q.click(); pg.wait_for_timeout(300)

undo=lambda:(pg.click('#toast button'),pg.wait_for_timeout(300))
pg.goto(O+'/'); pg.wait_for_timeout(1500)
pg.evaluate("""()=>{data.settings.focusMode=true;data.settings.calHidden=false;data.settings.calView='day';for(const t of ['오늘 일','시간 있는 일','영상 만들기','지난 일'])addUncategorizedToday(data,selected,t);
 for(const t of ['창고 일','창고 둘'])M.addTask(data,defaultTaskCat(),t);const v=M.calSet(data,{date:selected,start:600,end:660,title:'치과'});M.setDetail(data,'calendar:'+v.id,[{id:'m1',type:'text',text:'보험증',bold:false,checked:false}]);run(()=>{})}"""); pg.wait_for_timeout(500)
today=pg.evaluate("M.today()"); nxt=pg.evaluate("M.shift(M.today(),1)")
# TODAY
ok('시계 아이콘 자리에 창고 화살표',TD('오늘 일').locator('.cal-plan-button').count()==0 and TD('오늘 일').locator('.today-to-bank').is_visible())
TD('오늘 일').locator('.note-btn').click(); pg.wait_for_timeout(300); ok('메모 창에 시간 칸',pg.locator(W).is_visible() and pg.locator(D+'.detail-main').count()==1)
pg.fill(D+'.detail-main','준비물 적기'); lab('시작 시간').select_option('840'); ok('종료 시간도 따라감',lab('종료 시간').input_value()=='870'); ok('누르기 전에는 배정 안 됨',ev('오늘 일') is None)
press('시간 배정'); ok('시간 배정',ev('오늘 일')==[today,840,870,False,''],ev('오늘 일')); ok('적던 메모 유지',pg.input_value(D+'.detail-main')=='준비물 적기'); ok('목록에 시간 표시',TD('오늘 일').locator('.today-time').inner_text()=='14:00')
lab('시작 시간').select_option('900'); pg.wait_for_timeout(300); ok('바꾸면 바로 저장',ev('오늘 일')==[today,900,930,False,''],ev('오늘 일')); lab('시간 지정').uncheck(); pg.wait_for_timeout(300); ok('하루 종일',ev('오늘 일')[3] is True and not lab('시작 시간').is_visible()); lab('시간 지정').check(); pg.wait_for_timeout(300)
lab('일정 날짜').fill(nxt); ok('날짜는 입력이 끝난 뒤 저장',ev('오늘 일')[0]==today); pg.wait_for_timeout(1300); ok('다른 날로 옮김',ev('오늘 일')[0]==nxt and TD('오늘 일').count()==0,ev('오늘 일'))
lab('일정 날짜').fill(today); pg.mouse.click(5,5); pg.wait_for_timeout(400); ok('창을 바로 닫아도 날짜 저장',ev('오늘 일')[0]==today and not pg.locator('#detail-drawer').is_visible())
TD('오늘 일').locator('.today-time').click(); pg.wait_for_timeout(300); ok('시간을 눌러도 같은 창',lab('시작 시간').input_value()=='900'); press('시간 배정 해제'); ok('해제해도 할 일과 메모 유지',ev('오늘 일') is None and TD('오늘 일').count()==1 and pg.input_value(D+'.detail-main')=='준비물 적기'); undo(); ok('해제 되돌리기',ev('오늘 일')[1]==900); shut()
# repeat
TD('시간 있는 일').locator('.note-btn').click(); pg.wait_for_timeout(300); pg.fill(D+'.detail-main','반복 메모'); lab('반복').select_option('daily'); ok('종료일 칸 나타남',lab('반복 종료일').is_visible()); press('시간 배정'); r=ev('시간 있는 일'); ok('반복 시작',r and r[4],r); ok('반복 안내와 버튼',lab('반복').input_value()=='daily' and lab('반복').is_visible())
pg.fill(D+'.detail-main','고친 메모'); press('메모를 반복 전체에 적용'); ok('반복 전체에 메모',pg.evaluate("data.routines[0].memoBlocks[0].text")=='고친 메모'); lab('반복').select_option('none'); pg.wait_for_timeout(300); ok('반복 안 함을 고르면 바로 끝남',pg.evaluate("data.routines[0].until")==today and ev('시간 있는 일')[4]=='' and lab('반복').input_value()=='none'); shut()
# ending a repeat takes the untouched days ahead with it; a day with a memo of its own, a done day and a moved one stay
pg.evaluate('''()=>{for(const n of ['반복 할 일','반복 약속'])run(()=>{const t=M.today(),task=n==='반복 할 일',e=task&&M.assign(data,M.addTask(data,defaultTaskCat(),n).id,t),v=M.calSet(data,{execId:e?e.id:null,date:t,start:480,end:510,title:task?'':n});M.setDetail(data,M.calendarNoteKey(data,v),[{id:'b'+n.length+task,type:'text',text:'공통 메모',bold:false,checked:false}]);M.createRoutine(data,v,{freq:'daily'});M.materializeRoutines(data,[1,2,3,4,5,6].map(i=>M.shift(t,i)));
 const at=i=>data.calendarEvents.find(x=>x.routineId===v.routineId&&x.date===M.shift(t,i));M.setDetail(data,M.calendarNoteKey(data,at(2)),[{id:'own'+task,type:'text',text:'이 날만의 메모',bold:false,checked:false}]);M.calToggle(data,at(3));at(4).start=600;at(4).end=630})}''')
days=lambda n:pg.evaluate("n=>data.calendarEvents.filter(v=>calTitle(v)===n).map(v=>(new Date(v.date)-new Date(M.today()))/864e5).sort()",n); counts=lambda:pg.evaluate("[data.tasks.length,data.executions.length,Object.keys(data.details).length]")
for n in ('반복 할 일','반복 약속'):
    ok(n+': 미리 만들어진 날',days(n)==[0,1,2,3,4,5,6],days(n)); was=counts(); pg.evaluate("n=>openCalendarItem(data.calendarEvents.find(v=>calTitle(v)===n&&v.date===M.today()).id)",n); pg.wait_for_timeout(300); pg.screenshot(path=S+'when-repeat.png')
    lab('반복').select_option('weekdays'); pg.wait_for_timeout(200); ok(n+': 바꾸기 단추',pg.locator(W+'button',has_text='반복 바꾸기').is_visible()); press('반복 바꾸기'); ok(n+': 평일로',lab('반복').input_value()=='weekdays' and pg.evaluate("n=>data.routines.find(r=>r.title===n).freq",n)=='weekdays')
    undo(); ok(n+': 되돌리면 매일',days(n)==[0,1,2,3,4,5,6] and lab('반복').input_value()=='daily',days(n))
    lab('반복').select_option('none'); pg.wait_for_timeout(300); ok(n+': 손대지 않은 뒷날만 빠짐',days(n)==[0,2,3,4],days(n)); pg.evaluate("()=>{const t=selected;for(const i of [1,5,9]){selected=M.shift(M.today(),i);renderAll()}selected=t;renderAll()}"); ok(n+': 다시 생기지 않음',days(n)==[0,2,3,4],days(n))
    ok(n+': 이 날의 메모는 남음',pg.evaluate("n=>M.noteBlocks(data,M.calendarNoteKey(data,data.calendarEvents.find(v=>calTitle(v)===n&&v.date===M.today())))[0]?.text",n)=='공통 메모'); undo(); ok(n+': 되돌리기',days(n)==[0,1,2,3,4,5,6] and counts()==was,(days(n),counts(),was)); lab('반복').select_option('none'); pg.wait_for_timeout(300); shut()
pg.evaluate("()=>run(()=>{for(const v of data.calendarEvents.filter(v=>calTitle(v).startsWith('반복 ')))v.execId?M.deleteExecution(data,v.execId):0;data.calendarEvents=data.calendarEvents.filter(v=>v.execId?data.executions.some(e=>e.id===v.execId):v.title!=='반복 약속')})")
# calendar
def cal(t): n=pg.locator('#calendar [data-cal-event-id]',has_text=t).first; n.scroll_into_view_if_needed(); b=n.bounding_box(); pg.mouse.dblclick(b['x']+b['width']/2,b['y']+b['height']/2); pg.wait_for_timeout(400)
cal('오늘 일'); ok('캘린더의 할 일도 같은 창',pg.locator(W).is_visible() and pg.input_value(D+'.detail-main')=='준비물 적기' and not pg.evaluate("$('dialog').open")); ok('성공, 실패 버튼도 함께',pg.locator(D+'.detail-outcome-bar button').count()>=3); shut()
cal('치과'); ok('일정도 같은 창',pg.input_value(D+'.detail-main')=='보험증' and lab('시작 시간').input_value()=='600' and pg.locator(D+'select[aria-label="일정 분류"]').count()==1 and lab('행동 유형').count()==0); pg.fill(D+'.detail-title-editor','치과 검진'); pg.wait_for_timeout(300); lab('종료 시간').select_option('690'); pg.wait_for_timeout(300); ok('일정 제목과 시간',ev('치과 검진')==[today,600,690,False,''],ev('치과 검진'))
press('일정 삭제'); ok('일정 삭제',ev('치과 검진') is None and not pg.locator('#detail-drawer').is_visible()); undo(); cal('치과 검진'); ok('삭제 되돌리면 메모도',pg.input_value(D+'.detail-main')=='보험증'); shut()
pg.evaluate("calDialog({date:selected,start:480,end:510})"); pg.wait_for_timeout(300); pg.fill('#dialog .cal-title-edit','새 약속'); pg.click('#dialog .primary'); pg.wait_for_timeout(300); ok('새 일정 만들기',ev('새 약속')==[today,480,510,False,''])
pg.evaluate("checklistWriteRule(data,'c1',{title:'체크 항목',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:1,archived:false});run(()=>{})"); pg.wait_for_timeout(300); pg.locator('.checklist-row[data-checklist-id=c1] .checklist-title').hover(); pg.locator('.checklist-row[data-checklist-id=c1] .cal-plan-button').click(); pg.wait_for_timeout(300); press('시간 배정'); ok('체크리스트도 같은 창',ev('체크 항목')==[today,540,570,False,''],ev('체크 항목')); cal('체크 항목'); press('시간 배정 해제'); ok('체크리스트 시간 해제',ev('체크 항목') is None and pg.locator('.checklist-row[data-checklist-id=c1]').count()==1); shut()
# bank
pg.evaluate("()=>{M.goHome(data.settings,false);data.settings.homeTodayHidden=false;data.settings.bankHidden=false;save();renderAll()}"); pg.wait_for_timeout(400)
BK('창고 일').locator('.note-btn').click(); pg.wait_for_timeout(300); ok('창고 메모도 같은 창','그날 할 일로' in pg.inner_text(W)); pg.fill(D+'.detail-main','창고 메모'); press('시간 배정'); ok('창고에서 바로 배정하면 오늘 할 일로',TD('창고 일').count()==1 and ev('창고 일')[1]==540 and pg.locator(D+'.detail-outcome-bar').is_visible()); shut()
TD('창고 일').locator('.tasktext').hover(); TD('창고 일').locator('.today-to-bank').click(); pg.wait_for_timeout(300); ok('화살표로 창고에',TD('창고 일').count()==0 and BK('창고 일').count()==1 and ev('창고 일') is None and '시간은 해제' in pg.inner_text('#toast')); undo(); ok('되돌리면 시간까지',TD('창고 일').count()==1 and ev('창고 일')[1]==540)
BK('창고 둘').hover(); BK('창고 둘').locator('.bank-today').click(); pg.wait_for_timeout(300); ok('창고에서 오늘로',TD('창고 둘').count()==1)
# content vault
api=lambda:pg.evaluate("fetch('/api/ideas').then(r=>r.json())")
row=TD('영상 만들기'); row.locator('.note-btn').click(); pg.wait_for_timeout(300)
pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=c.height=8;c.getContext('2d').fillRect(0,0,8,8);const t=data.tasks.find(t=>t.title==='영상 만들기'),id='img-test-1',src=c.toDataURL('image/jpeg',.8);
 M.setDetailWithImages(data,M.taskNoteKey(t.id),[{id:'h',type:'heading',text:'한국어 발음',bold:false,checked:false},{id:'a',type:'text',text:'받침 설명',bold:false,checked:false},{id:'b',type:'check',text:'촬영',bold:false,checked:true},{id:'l',type:'link',text:'https://example.com/a',bold:false,checked:false},{id:'i',type:'image',text:'그림',imageId:id,bold:false,checked:false}],{[id]:src});save()}"""); shut()
pg.mouse.move(5,5); pg.wait_for_timeout(100); SHOWN=lambda:row.locator('.row-to-idea').evaluate("e=>getComputedStyle(e).opacity==='1'"); ok('콘텐츠 창고 아이콘은 평소에 숨김',not SHOWN()); row.hover(); ok('마우스를 올리면 보임',SHOWN()); row.locator('.tasktext').hover(); row.locator('.row-to-idea').click(); wait(lambda:TD('영상 만들기').count()==0)
i=next((x for x in api()['ideas'] if x['title']=='영상 만들기'),None); d=i and i['doc']; ok('제목, 메모, 링크, 이미지가 함께',bool(d) and d['sections'][0]['title']=='한국어 발음' and d['sections'][0]['text']=='받침 설명\n☑ 촬영' and d['links'][0]['url']=='https://example.com/a' and len(d['images'])==1,i)
ok('이미지가 열림',pg.evaluate("i=>fetch('/api/ideas/image/'+i).then(async r=>r.ok&&(await r.blob()).type)",d['images'][0])=='image/jpeg'); undo(); ok('되돌리면 메모째 돌아오고 아이디어와 이어짐',TD('영상 만들기').count()==1 and pg.evaluate("i=>{const t=data.tasks.find(t=>t.title==='영상 만들기');return t.ideaId===i&&M.noteBlocks(data,M.taskNoteKey(t.id)).length===5}",i['id']))
TD('영상 만들기').locator('.note-btn').click(); pg.wait_for_timeout(200); pg.evaluate("()=>{const t=data.tasks.find(t=>t.title==='영상 만들기');M.setDetail(data,M.taskNoteKey(t.id),[{id:'n',type:'text',text:'추가로 적음',bold:false,checked:false}]);save()}"); shut()
row.hover(); row.locator('.tasktext').hover(); row.locator('.row-to-idea').click(); wait(lambda:TD('영상 만들기').count()==0); z=[x for x in api()['ideas'] if x['title']=='영상 만들기']; ok('온 곳으로 돌아가면 하나로, 새 메모는 뒤에 추가',len(z)==1 and [s['text'] for s in z[0]['doc']['sections']]==['받침 설명\n☑ 촬영','추가로 적음'],z)
cx.route('**/api/ideas',lambda r:r.abort()); row2=TD('지난 일'); row2.hover(); row2.locator('.tasktext').hover(); row2.locator('.row-to-idea').click(); pg.wait_for_timeout(700); ok('연결이 끊기면 할 일은 그대로',TD('지난 일').count()==1 and '그대로' in pg.inner_text('#toast')); cx.unroute('**/api/ideas')
q=cx.new_page(); q.goto(O+'/ideas'); q.wait_for_timeout(1500); ok('콘텐츠 창고에서 분류가 정해짐',next(x for x in api()['ideas'] if x['title']=='영상 만들기')['space']=='korean',[x['space'] for x in api()['ideas']]); q.close()
pg.click('#today .today-idea-import'); wait(lambda:pg.locator('.idea-import-row').count()); ok('별표하지 않은 것도 가져올 수 있음',pg.locator('.idea-import-row',has_text='영상 만들기').count()==1); pg.fill('.idea-import-search','없는말'); ok('검색','없습니다' in pg.inner_text('.idea-import-list')); pg.fill('.idea-import-search','한국어 영상')
pg.locator('.idea-import-row button',has_text='오늘 할 일로').click(); pg.wait_for_timeout(300); ok('바로 오늘 할 일로','추가됨' in pg.inner_text('.idea-import-row')); pg.evaluate("close()"); ok('오늘 목록에 있음',TD('영상 만들기').count()==1)
# alignment, narrow, phone
AL="""s=>{const bad=[];for(const row of document.querySelectorAll(s)){const y=[...row.querySelectorAll('button')].filter(n=>n.offsetWidth).map(n=>{const r=n.getBoundingClientRect();return r.top+r.height/2});if(Math.max(...y)-Math.min(...y)>1)bad.push(y)}return bad}"""
TD('창고 일').hover(); z=pg.evaluate(AL,'#today .today-compact-actions'); ok('오늘 아이콘 높이',not z,z); BK('지난').count(); pg.evaluate("run(()=>M.addTask(data,defaultTaskCat(),'줄맞춤'))"); BK('줄맞춤').hover(); z=pg.evaluate(AL,'#bank .bankrow .task-actions'); ok('창고 아이콘 높이',not z,z); TD('창고 일').hover(); pg.screenshot(path=S+'when1.png')
x=pg.evaluate("(()=>{const c=q=>document.querySelector(q).getBoundingClientRect(),t=c('#today .today-task-row:not(.x) .checklist-memo'),k=c('.checklist-row[data-checklist-id=c1] .checklist-memo');return Math.abs((t.left+t.width/2)-(k.left+k.width/2))})()"); print('memo column gap',x)
TD('창고 일').locator('.note-btn').click(); pg.wait_for_timeout(300); pg.screenshot(path=S+'when2.png'); shut(); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1200)
pg.set_viewport_size({'width':390,'height':844}); pg.reload(); pg.wait_for_timeout(2200); pg.evaluate("openRowSheet(document.querySelector('#today .today-task-row'))"); pg.wait_for_timeout(200); t=pg.inner_text('#phone-sheet'); ok('휴대폰 메뉴',all(w in t for w in ('메모 · 시간 정하기','창고로 옮기기','콘텐츠 창고로 옮기기')),t)
pg.locator('#phone-sheet button',has_text='메모 · 시간 정하기').click(); pg.wait_for_timeout(400); z=pg.evaluate("(()=>{const d=document.querySelector('#detail-drawer .detail-body');return [d.scrollWidth,d.clientWidth]})()"); ok('휴대폰 메모 창에 시간, 넘침 없음',pg.locator(W).is_visible() and z[0]<=z[1],z); pg.screenshot(path=S+'when3.png')
finish()
