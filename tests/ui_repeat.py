"""체크리스트 일정의 반복: 시작, 다음 날에 저절로 들어감, 이 날만 해제, 시간 바꾸기, 반복 종료, 알림, 두 기기, 옮기기와 삭제 (V5.89)."""
from lib import *
from lib import _route
W='#detail-drawer .detail-time '; lab=lambda n:pg.locator(W+'[aria-label="%s"]'%n)
def press(t):
    q=pg.locator(W+'button',has_text=t).first
    if not q.is_visible(): pg.locator(W+'.when-more').click()
    q.click(); pg.wait_for_timeout(300)
at=lambda n,i='c1':pg.evaluate("([n,i])=>{const v=data.calendarEvents.filter(v=>v.checklistId===i&&v.date===M.shift(M.today(),n));return v.length===1?[v[0].start,v[0].end,!!v[0].allDay]:v.length}",[n,i])
see=lambda n:(pg.evaluate("n=>{closeDetail();selected=M.shift(M.today(),n);renderAll()}",n),pg.wait_for_timeout(250))
def edit(n,i='c1'): see(n); pg.evaluate("i=>openCalendarItem(data.calendarEvents.find(v=>v.checklistId===i&&v.date===selected).id)",i); pg.wait_for_timeout(300)
undo=lambda:(pg.click('#toast button'),pg.wait_for_timeout(300))
pg.goto(O+'/'); pg.wait_for_timeout(1300); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1200)
pg.evaluate("""()=>run(()=>{data.settings.focusMode=true;data.settings.calHidden=false;data.settings.calView='day';const all=[0,1,2,3,4,5,6],r={category:'',categoryId:'',source:'manual',unit:'check',target:1,archived:false};
 checklistWriteRule(data,'c1',{...r,title:'정리',days:all,order:1});checklistWriteRule(data,'c2',{...r,title:'운동',days:all,order:2});weeklyWriteRule(data,'w1',{...r,title:'주간 정리',unit:'count',order:1});
 for(const i of ['c1','c2','weekly:w1'])scheduleChecklistCalendar(data,i,M.today(),540,600,i==='c1')})"""); pg.wait_for_timeout(400)
edit(0); ok('반복 고르는 칸',lab('반복').count()==1); pg.screenshot(path=S+'rp-none.png'); lab('반복').select_option('daily'); ok('종료일 칸',lab('반복 종료일').is_visible()); pg.screenshot(path=S+'rp-pick.png'); press('반복 시작')
ok('반복 표시',lab('반복').input_value()=='daily'); ok('일정은 계속 체크리스트에 연결',at(0)==[540,600,True],at(0)); pg.screenshot(path=S+'rp-on.png')
see(1); ok('내일도 저절로',at(1)==[540,600,True],at(1)); ok('반복 표시가 캘린더에',pg.locator('#calendar [data-cal-event-id]',has_text='정리').locator('.cal-repeat').count()==1); pg.screenshot(path=S+'rp-next.png')
# V5.99: the next day can be ticked ahead, and no category looks the same here as in the list
E1=pg.locator('#calendar [data-cal-event-id]',has_text='정리'); D1="[M.shift(M.today(),1),M.today()].map(d=>checklistOutcome(data,checklistRules(data,d).find(x=>x.id==='c1'),d))"
ok('분류가 없으면 미분류, 회색',E1.locator('.cal-category-badge').inner_text()=='미분류' and pg.evaluate("n=>{const a=document.createElement('i');a.style.color=toneShow('#929ba2').strip;const b=document.createElement('i');b.style.color=n.style.getPropertyValue('--type-color');document.body.append(a,b);const r=getComputedStyle(a).color===getComputedStyle(b).color;a.remove();b.remove();return r}",E1.element_handle()))
E1.locator('.cal-check').check(); pg.wait_for_timeout(400); ok('내일 것을 미리 체크, 오늘은 그대로',pg.evaluate(D1)==['success','pending'],pg.evaluate(D1)); ok('체크가 화면에 남음',E1.locator('.cal-check').is_checked()); pg.screenshot(path=S+'rp-ahead.png')
E1.locator('.cal-check').uncheck(); pg.wait_for_timeout(400); ok('다시 누르면 풀림',pg.evaluate(D1)==['pending','pending'],pg.evaluate(D1))
pg.evaluate("run(()=>writeCalendarLife(data,data.calendarEvents.find(v=>v.checklistId==='c1'&&v.date===M.today()).id,{category:categoryAll(data)[0].title,categoryId:categoryAll(data)[0].id}))"); pg.wait_for_timeout(300); ok('분류를 정하면 그 이름과 색',E1.locator('.cal-category-badge').inner_text().strip()==pg.evaluate("categoryAll(data)[0].title.trim()") and pg.evaluate("n=>n.style.getPropertyValue('--type-color')===toneShow(categoryBase(data,categoryAll(data)[0])||'#929ba2').strip",E1.element_handle()),[E1.locator('.cal-category-badge').inner_text(),pg.evaluate("categoryAll(data)[0].title"),pg.evaluate("n=>[n.style.getPropertyValue('--type-color'),toneShow(categoryBase(data,categoryAll(data)[0])||'#929ba2').strip]",E1.element_handle())]); pg.evaluate("run(()=>checklistWriteRule(data,'c1',{categoryId:'',category:''}))")
pg.evaluate("()=>{run(()=>{const t=M.shift(M.today(),1);weeklyWriteRule(data,'w2',{category:'',categoryId:'',source:'manual',unit:'count',target:1,archived:false,title:'요일 일',order:2},M.today());for(const d of new Set([M.today(),t]))weeklySetWeekdays(data,'w2',d,[new Date(t+'T12:00').getDay()])});renderAll()}"); pg.wait_for_timeout(300)
E2=pg.locator('#calendar [data-cal-event-id]',has_text='요일 일'); D2="weeklyMarks(data,weeklyStart(M.shift(M.today(),1)),'w2')[new Date(M.shift(M.today(),1)+'T12:00').getDay()]===true"
E2.locator('.cal-check').check(); pg.wait_for_timeout(400); ok('주간의 내일 요일도 미리 체크',pg.evaluate(D2) and E2.locator('.cal-check').is_checked()); E2.locator('.cal-check').uncheck(); pg.wait_for_timeout(300); ok('주간도 다시 풀림',not pg.evaluate(D2) and not E2.locator('.cal-check').is_checked()); pg.evaluate("run(()=>weeklyWriteRule(data,'w2',{archived:true}))")
ok('반복하지 않은 항목은 그대로',at(1,'c2')==0); see(3); see(-1); ok('지난 날에는 만들지 않음',at(-1)==0)
# the month view writes many days at once, each only once
pg.evaluate("()=>{selected=M.today();data.settings.calView='month';renderAll();renderAll()}"); pg.wait_for_timeout(400); ok('날마다 하나씩',pg.evaluate("()=>{const l=data.calendarEvents.filter(v=>v.checklistId==='c1').map(v=>v.date);return l.length===new Set(l).size&&l.length>1}")); pg.evaluate("()=>{data.settings.calView='day';renderAll()}")
# one day off stays off
edit(1); press('이 날만 해제'); see(1); ok('이 날만 빠짐',at(1)==0 and at(3)==[540,600,True],(at(1),at(3))); undo2=pg.evaluate("()=>{renderAll();return 1}"); ok('다시 그려도 빠진 채로',at(1)==0)
# one day at another time, then for all the days after it
edit(0); lab('시간 지정').check(); pg.wait_for_timeout(250); lab('시작 시간').select_option('1320'); pg.wait_for_timeout(300); ok('이 날만 바뀜',at(0)[:1]==[1320] and at(3)==[540,600,True],(at(0),at(3))); ok('다른 시간이라고 알림',pg.locator('.when-own').is_visible()); pg.screenshot(path=S+'rp-own.png')
press('앞으로도 이 시간으로'); ok('뒷날도 같은 시간',at(3)==at(0) and at(3)[2] is False,(at(0),at(3))); ok('알림 줄 사라짐',pg.locator('.when-own').count()==0); see(8); ok('새로 생기는 날도',at(8)==at(3),at(8))
# reminders reach the days nobody has looked at yet
ok('안 열어 본 날도 알림',pg.evaluate("()=>{reminderWrite(data,'daily:c1',{before:[0],at:[],times:[],again:0});const now=Date.now(),days=new Set(reminderPlan(data,now).filter(x=>x.open.startsWith('check:c1|')).map(x=>x.open.split('|')[1]));return !data.calendarEvents.some(v=>v.checklistId==='c1'&&v.date===M.shift(M.today(),6))||days.has(M.shift(M.today(),6))}"))
ok('빠진 날은 알림도 없음',not pg.evaluate("()=>reminderPlan(data).some(x=>x.open==='check:c1|'+M.shift(M.today(),1))"))
# weekdays and weekly items
edit(0,'weekly:w1'); wd=pg.evaluate("new Date(M.today()+'T12:00:00').getDay()"); lab('반복').select_option('weekly'); press('반복 시작'); see(7); ok('주간 항목은 다음 주 같은 요일에',at(7,'weekly:w1')==[540,600,False],at(7,'weekly:w1')); see(5); ok('다른 요일에는 없음',at(5,'weekly:w1')==0)
# a second device looks at the same days
pg.evaluate("()=>{selected=M.today();renderAll();save()}"); wait(lambda:pg.evaluate("cloudStatus")=='저장 완료',20)
keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage))"); c2=b.new_context(viewport={'width':1200,'height':900},timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e)))
p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); p2.goto(O+'/'); p2.wait_for_timeout(2000)
for p in (pg,p2): p.evaluate("()=>{selected=M.shift(M.today(),15);renderAll()}")
pg.wait_for_timeout(14000); p2.wait_for_timeout(9000); n="()=>data.calendarEvents.filter(v=>v.checklistId==='c1'&&v.date===M.shift(M.today(),15)).length"
ok('두 기기가 같은 날을 열어도 하나, 충돌 없음',pg.evaluate(n)==1 and p2.evaluate(n)==1 and not pg.evaluate("cloudBlocked") and not p2.evaluate("cloudBlocked"),(pg.evaluate("[cloudStatus,cloudBlocked]"),p2.evaluate("[cloudStatus,cloudBlocked]"))); c2.close()
# done days stay when the repeat ends, the days ahead leave, and it can be taken back
edit(0); lab('반복').select_option('none'); pg.wait_for_timeout(300); ok('뒷날 일정은 빠짐',at(3)==0 and at(8)==0 and at(0)!=0,(at(0),at(3))); ok('다시 반복을 고를 수 있음',lab('반복').input_value()=='none'); undo(); ok('되돌리기',at(3)!=0 and pg.evaluate("!!checklistRepeat(data,'c1')"))
edit(0); d=pg.evaluate("()=>{for(let i=2;i<9;i++){const w=new Date(M.shift(M.today(),i)+'T12:00:00').getDay();if(w===0)return i}}"); see(d); ok('일요일에도 있음',at(d)!=0); edit(0); lab('반복').select_option('weekdays'); press('반복 바꾸기'); see(d); ok('평일로 바꾸면 일요일은 빠짐',at(d)==0 and at(0)!=0); see(1); ok('빼 둔 날은 계속 빠짐',at(1)==0); see(d+1)
# moving the item to the weekly list keeps the repeat; deleting it takes the days ahead with it
pg.evaluate("()=>run(()=>checklistArchiveItem('c1',M.today(),'daily'))"); pg.wait_for_timeout(300); ok('항목을 지우면 뒷날 일정도 빠짐',at(3)==0 and not pg.evaluate("!!checklistRepeat(data,'c1')"))
# a repeat with the first assignment, from the checklist itself
pg.evaluate("()=>{run(()=>{data.calendarEvents=data.calendarEvents.filter(v=>v.checklistId!=='c2')});selected=M.today();renderAll();openChecklistWhen('c2',M.today())}"); pg.wait_for_timeout(300); lab('반복').select_option('weekdays'); press('시간 배정'); ok('처음 넣을 때도 반복',pg.evaluate("checklistRepeat(data,'c2')?.freq")=='weekdays')
d=pg.evaluate("()=>{for(let i=1;i<9;i++){const w=new Date(M.shift(M.today(),i)+'T12:00:00').getDay();if(w===0)return i}}"); see(d); ok('일요일에는 없음',at(d,'c2')==0); see(d+1); ok('월요일에는 있음',at(d+1,'c2')!=0)
# without a repeat nothing about the record changes
pg.evaluate("()=>{selected=M.today();run(()=>checklistRepeatStop(data,'c2'))}"); ok('빈 반복 기록',pg.evaluate("Object.keys(checklistRepeatMap(data)).join()")=='weekly:w1',pg.evaluate("Object.keys(checklistRepeatMap(data)).join()"))
finish()
