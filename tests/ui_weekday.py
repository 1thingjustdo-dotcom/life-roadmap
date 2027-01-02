"""주간 체크리스트에서 고른 요일이 캘린더 종일 칸에 저절로 놓임: 시간 배정, 해제, 요일 바꾸기, 완료 연동, 반복, 두 기기. TODAY의 구분선 (V5.98)."""
from lib import *
from lib import _route
ev=lambda n,i='w1',p=pg:p.evaluate("([n,i])=>data.calendarEvents.filter(v=>v.checklistId==='weekly:'+i&&v.date===M.shift(M.today(),n)).map(v=>v.allDay?'종일':v.start)",[n,i])
see=lambda n,p=pg:(p.evaluate("n=>{closeDetail();selected=M.shift(M.today(),n);renderAll()}",n),p.wait_for_timeout(250))
days=lambda l,i='w1':(pg.evaluate("([i,l])=>run(()=>weeklySetWeekdays(data,i,M.today(),l))",[i,l]),pg.wait_for_timeout(200))
chip=lambda t:pg.locator('#calendar .cal-all-day .cal-month-event',has_text=t)
pg.goto(O+'/'); pg.wait_for_timeout(1300); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1200)
wd=pg.evaluate("new Date(M.today()+'T12:00:00').getDay()"); D=lambda n:(wd+n)%7
pg.evaluate("""([a,c])=>run(()=>{data.settings.focusMode=true;data.settings.calHidden=false;data.settings.calView='day';checklistFold.weekly=false;const r={category:'',categoryId:'',source:'manual',unit:'count',target:1,archived:false};
 weeklyWriteRule(data,'w1',{...r,title:'장보기',order:1,weekdays:[a,c]});weeklyWriteRule(data,'w2',{...r,title:'요일 없는 일',order:2});for(let i=0;i<4;i++)checklistWriteRule(data,'c'+i,{...r,unit:'check',title:'매일 '+i,days:[0,1,2,3,4,5,6],order:i});addUncategorizedToday(data,M.today(),'할 일')})""",[D(0),D(2)]); pg.wait_for_timeout(400)
ok('오늘 종일 칸에 놓임',ev(0)==['종일'] and chip('장보기').count()==1,ev(0)); ok('요일이 없는 항목은 놓지 않음',ev(0,'w2')==[])
see(1); ok('고르지 않은 요일에는 없음',ev(1)==[]); see(2); ok('고른 다른 요일에도',ev(2)==['종일']); see(7); ok('다음 주에도',ev(7)==['종일']); see(-7); ok('지난 날에는 만들지 않음',ev(-7)==[])
pg.evaluate("()=>{selected=M.today();data.settings.calView='month';renderAll();renderAll()}"); ok('여러 번 그려도 하루에 하나',pg.evaluate("()=>{const l=data.calendarEvents.filter(v=>v.checklistId==='weekly:w1').map(v=>v.date);return l.length>2&&l.length===new Set(l).size}")); pg.evaluate("()=>{data.settings.calView='day';renderAll()}"); pg.wait_for_timeout(300)
# waiting for a time is not yet having one
row=pg.locator('[data-weekly-id=w1]'); ok('시간을 정하기 전에는 목록에서 흐려지지 않음','is-planned' not in row.get_attribute('class') and 'assigned' not in row.get_attribute('class'),row.get_attribute('class'))
# given a time with the mouse
pg.evaluate("()=>{const s=$('calendar').querySelector('.cal-scroll');if(s)s.scrollTop=0}"); t=pg.locator('#calendar .cal-track').first.bounding_box(); chip('장보기').drag_to(pg.locator('#calendar .cal-track').first,source_position={'x':60,'y':9},target_position={'x':120,'y':min(200,t['height']/2)}); pg.wait_for_timeout(500)
ok('끌어서 시간 배정',len(ev(0))==1 and ev(0)[0]!='종일' and chip('장보기').count()==0,ev(0)); see(0); ok('다시 그려도 하나',len(ev(0))==1 and ev(0)[0]!='종일',ev(0)); ok('이 날만 바뀜',ev(2)==['종일'])
ok('목록에 시간 표시','assigned' in row.get_attribute('class'))
back=lambda:(pg.evaluate("()=>{const v=data.calendarEvents.find(v=>v.checklistId==='weekly:w1'&&v.date===selected);run(()=>returnChecklistCalendar(data,v.id))}"),pg.wait_for_timeout(250))
back(); ok('시간을 해제하면 종일 칸으로',ev(0)==['종일'],ev(0)); back(); see(0); ok('종일 칸에서 해제하면 그 날만 빠짐',ev(0)==[] and ev(2)==['종일'],(ev(0),ev(2)))
# the choice of weekdays leads
days([D(2)]); days([D(0),D(2)]); ok('요일을 다시 고르면 다시 놓임',ev(0)==['종일'],ev(0)); days([D(2)]); ok('요일을 빼면 빠짐',ev(0)==[]); pg.evaluate("stepHistory(true)"); pg.wait_for_timeout(300); ok('되돌리기',ev(0)==['종일'] and D(0) in pg.evaluate("weeklyRules(data,M.today()).find(x=>x.id==='w1').weekdays"),ev(0))
pg.evaluate("()=>run(()=>scheduleChecklistCalendar(data,'weekly:w1',M.today(),600,660))"); days([D(2)]); ok('직접 시간을 정한 일정은 지우지 않음',ev(0)==[600],ev(0)); days([D(0),D(2)]); back(); ok('하나로 유지',ev(0)==['종일'],ev(0))
# moved to another day, then released
see(2); pg.evaluate("()=>{const v=data.calendarEvents.find(v=>v.checklistId==='weekly:w1'&&v.date===selected);run(()=>scheduleChecklistCalendar(data,v.checklistId,M.shift(selected,1),600,630,false,v.id))}"); see(2); ok('다른 날로 옮기면 원래 날에 또 생기지 않음',ev(2)==[] and ev(3)==[600],(ev(2),ev(3))); see(3); back(); ok('해제하면 원래 요일로',ev(2)==['종일'] and ev(3)==[],(ev(2),ev(3)))
# done in one place is done in the other
see(0); mark="weeklyMarks(data,weeklyStart(M.today()),'w1')["+str(wd)+"]===true"; chip('장보기').locator('.cal-check').click(); pg.wait_for_timeout(300); ok('캘린더에서 완료하면 요일 표시',pg.evaluate(mark) and row.locator('.week-day.is-done').count()==1); ok('캘린더에도 완료',chip('장보기').locator('.cal-check').is_checked())
row.locator('.week-day.is-done').evaluate("n=>n.click()"); pg.wait_for_timeout(300); ok('요일을 풀면 캘린더도 풀림',not chip('장보기').locator('.cal-check').is_checked() and not pg.evaluate(mark)); pg.evaluate("()=>strategyChange(()=>weeklySetOutcome(data,'w1',M.today(),'success'))"); pg.wait_for_timeout(300); ok('동그라미로 완료해도 연동',chip('장보기').locator('.cal-check').is_checked()); chip('장보기').locator('.cal-check').click(); pg.wait_for_timeout(300); ok('캘린더에서 취소',not pg.evaluate(mark) and not chip('장보기').locator('.cal-check').is_checked())
# a repeat with a time of its own takes the place of the waiting entry
see(2); see(0); pg.evaluate("c=>run(()=>{const v=scheduleChecklistCalendar(data,'weekly:w1',M.today(),600,660);checklistRepeatStart(data,v,{freq:'weekly',days:c})})",[D(0),D(2)]); see(2); ok('반복 시간을 정하면 그 시간으로',ev(2)==[600],ev(2)); see(0); ok('오늘도 하나',ev(0)==[600],ev(0)); pg.evaluate("()=>run(()=>checklistRepeatStop(data,'weekly:w1'))"); see(2); ok('반복을 끝내면 종일 칸으로',ev(2)==['종일'],ev(2))
# clearing and deleting stay as asked
see(0); pg.evaluate("()=>run(()=>clearCalendarDate(data,M.today(),calendarClearTargets(data,M.today()).map(v=>v.id)))"); see(0); ok('캘린더를 비우면 그 날은 비어 있음',ev(0)==[]); see(2); pg.evaluate("()=>run(()=>scheduleChecklistCalendar(data,'weekly:w1',selected,600,660))"); pg.evaluate("()=>deleteCalendarBlock(data.calendarEvents.find(v=>v.checklistId==='weekly:w1'&&v.date===selected).id)"); see(2); ok('Delete로 지우면 그 날은 빠짐',ev(2)==[],ev(2)); pg.screenshot(path=S+'wd-day.png')
# the same days on a second device
pg.evaluate("()=>{selected=M.today();renderAll();save()}"); wait(lambda:pg.evaluate("cloudStatus")=='저장 완료',20)
keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage))"); c2=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e)))
p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); p2.goto(O+'/'); p2.wait_for_timeout(2000)
for p in (pg,p2): see(14,p)
pg.wait_for_timeout(14000); p2.wait_for_timeout(9000); ok('두 기기가 같은 날을 열어도 하나, 충돌 없음',ev(14)==['종일'] and ev(14,'w1',p2)==['종일'] and not pg.evaluate("cloudBlocked") and not p2.evaluate("cloudBlocked"),(ev(14),ev(14,'w1',p2)))
# the line between the daily list and today's tasks
LINE="""()=>{const d=$('home-checklist-panel'),t=$('today'),p=t.parentElement,s=getComputedStyle(t),r=t.getBoundingClientRect(),q=p.getBoundingClientRect(),h=t.querySelector('.today-tasks-heading').getBoundingClientRect(),g=d.querySelector('.strategy-heading').getBoundingClientRect();return {pair:p.classList.contains('home-today-pair'),line:parseFloat(s.borderTopWidth),same:s.borderTopColor===getComputedStyle(p).borderTopColor,wide:Math.abs(r.left-q.left)<=6&&Math.abs(r.right-q.right)<=6,edges:Math.abs(h.left-g.left)<=1&&Math.abs(h.right-g.right)<=1,below:r.top>=d.getBoundingClientRect().bottom-1}}"""
def line(p,name):
    x=p.evaluate(LINE); ok('구분선: '+name,x['pair'] and x['line']>=2 and x['same'] and x['wide'] and x['edges'] and x['below'],x)
see(0); line(pg,'집중'); pg.evaluate("$('theme-toggle').click()"); pg.wait_for_timeout(200); line(pg,'어두운 화면'); pg.evaluate("()=>{$('theme-toggle').click();run(()=>{data.settings.focusMode=false})}"); pg.wait_for_timeout(400); line(pg,'홈'); ok('홈의 TODAY에 스크롤이 생기지 않음',pg.evaluate("()=>{const n=$('today-panel').querySelector('.home-today-pair');return n.scrollHeight<=n.clientHeight+1}"))
see(0,p2); p2.evaluate("setPhoneTab('today')"); p2.wait_for_timeout(300); line(p2,'휴대폰'); c2.close()
# a removed item leaves the days ahead
see(14); pg.evaluate("()=>{run(()=>checklistArchiveItem('w1',M.today(),'weekly'))}"); pg.wait_for_timeout(200); ok('항목을 지우면 앞날에서도 빠짐',pg.evaluate("!data.calendarEvents.some(v=>v.checklistId==='weekly:w1'&&v.date>M.today()&&v.allDay)")); ok('남은 표시 없음',pg.evaluate("!data.executionSystem.weekdayMade?.w1"),pg.evaluate("data.executionSystem.weekdayMade"))
finish()
