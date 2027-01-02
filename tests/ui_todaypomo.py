"""TODAY rows open their own Pomodoro: the icon waits for the pointer, an item without a time is put on the calendar now."""
from lib import *
pg.goto(O+'/'); pg.wait_for_timeout(1500)
pg.evaluate("""()=>{data.settings.focusMode=true;data.settings.calHidden=false;data.settings.calView='day';const t=M.today(),all=[0,1,2,3,4,5,6];run(()=>{
 for(const n of ['시간 없는 일','시간 있는 일'])addUncategorizedToday(data,t,n);const at=n=>data.executions.find(e=>M.task(data,e.taskId).title===n);M.calSet(data,{execId:at('시간 있는 일').id,date:t,start:600,end:660});
 checklistWriteRule(data,'d0',{title:'수익화 핵심',source:'manual',unit:'check',target:1,days:all,order:0,archived:false});checklistWriteRule(data,'d1',{title:'운동',source:'manual',unit:'check',target:1,days:all,order:1,archived:false});checklistWriteRule(data,'d2',{title:'글쓰기 분량',source:'manual',unit:'count',target:3,days:all,order:2,archived:false});
 scheduleChecklistCalendar(data,'d1',t,780,810);weeklyWriteRule(data,'w0',{title:'주간 일',source:'manual',unit:'count',target:1,order:0,archived:false});weeklyWriteRule(data,'w1',{title:'요일 일',source:'manual',unit:'count',target:1,order:1,archived:false});weeklySetWeekdays(data,'w1',t,[1,3]);
 });checklistFold.daily=checklistFold.weekly=false;renderAll()}"""); pg.keyboard.press('3'); pg.wait_for_timeout(700)
T=lambda n:pg.locator('#today .today-task-row',has_text=n); C=lambda i:pg.locator('#today-panel .checklist-row[data-checklist-id=%s],#today-panel .checklist-row[data-weekly-id=%s]'%(i,i)).first
shown=lambda r:r.locator('.today-pomo').evaluate("n=>getComputedStyle(n).opacity==='1'&&n.getClientRects().length>0")
s=lambda:pg.evaluate("pomoSession&&{title:pomoSession.title,status:pomoSession.status,open:pomoDeskOpen}"); ev=lambda q:pg.evaluate("q=>{const v=data.calendarEvents.find(v=>calTitle(v)===q);return v?[v.date===M.today(),v.start,v.end,!!v.allDay]:null}",q); back=lambda:(pg.evaluate("pomoMinimize()"),pg.wait_for_timeout(300))
print({i:C(i).count() for i in ('d0','d1','d2','w0','w1')})
for w in (1900,1400):
    pg.set_viewport_size({'width':w,'height':1000}); pg.wait_for_timeout(400)
    for n,r in (('할 일',T('시간 없는 일')),('시간 있는 할 일',T('시간 있는 일')),('체크리스트',C('d0')),('시간 있는 체크리스트',C('d1')),('분량',C('d2')),('주간',C('w0')),('주간 요일',C('w1'))):
        pg.mouse.move(5,5); pg.wait_for_timeout(120); hid=not shown(r); r.scroll_into_view_if_needed(); r.locator('.checklist-title,.weekly-action-field,.tasktext').first.hover(); pg.wait_for_timeout(150)
        q=r.evaluate("""r=>{const v=[...r.querySelectorAll('.checklist-row-actions>button,.week-day-pick,.week-day,.checklist-number')].filter(n=>n.getClientRects().length&&getComputedStyle(n).opacity==='1').map(n=>{const a=n.getBoundingClientRect();return [n.className,a.left,a.right]}).sort((a,b)=>a[1]-b[1]);return v.slice(1).every((x,i)=>x[1]>=v[i][2]-1)?'':v}""")
        ok('%d %s: 올리면 보이고 겹치지 않음'%(w,n),hid and shown(r) and q=='',[hid,shown(r),q]); pg.screenshot(path=S+'tp_%d_%s.png'%(w,n.replace(' ','_')))
pg.set_viewport_size({'width':1900,'height':1000}); pg.wait_for_timeout(300)
def go(r): r.scroll_into_view_if_needed(); r.locator('.checklist-title,.weekly-action-field,.tasktext').first.hover(); r.locator('.today-pomo').click(); pg.wait_for_timeout(500)
n0=pg.evaluate("data.calendarEvents.length"); go(T('시간 있는 일')); ok('시간 있는 할 일: 그 일로 열림',s()=={'title':'시간 있는 일','status':'ready','open':True} or (s()['title']=='시간 있는 일' and s()['open']),s()); ok('시간은 그대로',ev('시간 있는 일')==[True,600,660,False] and pg.evaluate("data.calendarEvents.length")==n0)
pg.screenshot(path=S+'tp_open.png'); pg.click('.pomo-primary'); pg.wait_for_timeout(300); ok('시작됨',s()['status']=='running',s()); back()
r=T('시간 있는 일'); r.locator('.checklist-title,.weekly-action-field,.tasktext').first.hover(); ok('진행 중 표시','is-active' in r.locator('.today-pomo').get_attribute('class')); pg.mouse.move(5,5)
now=pg.evaluate("Math.min(1410,Math.floor((new Date().getHours()*60+new Date().getMinutes())/10)*10)"); go(C('d0')); v=ev('수익화 핵심'); ok('시간 없는 체크리스트: 지금 시간에 배정하고 열림',v and v[0] and abs(v[1]-now)<=10 and v[2]-v[1]==30 and s()['title'].startswith('수익화 핵심') and s()['open'],[v,s()])
ok('되돌리기 안내','되돌리기' in pg.inner_text('#toast')); back(); go(T('시간 없는 일')); ok('시간 없는 할 일도',ev('시간 없는 일') and s()['title']=='시간 없는 일',s()); ok('앞의 타이머는 멈춰 둠',pg.evaluate("Object.values(pomoParked).some(x=>x.title==='시간 있는 일'&&x.status==='paused')"))
pg.click('#toast button'); pg.wait_for_timeout(400); ok('되돌리면 배정 해제, 할 일은 그대로',ev('시간 없는 일') is None and pg.evaluate("data.executions.some(e=>M.task(data,e.taskId).title==='시간 없는 일')")); back()
go(C('w0')); ok('주간 항목도',ev('주간 일') and s()['title'].startswith('주간 일'),s()); back()
pg.evaluate("setDate(M.shift(M.today(),1))"); pg.wait_for_timeout(400); ok('다른 날짜에는 없음',pg.locator('#today .today-pomo,.daily-checklist .today-pomo').count()==0); pg.evaluate("setDate(M.today())")
# phone: in the row menu, not in the row
from lib import _route
c2=b.new_context(viewport={'width':360,'height':740},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p=c2.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.goto(O+'/'); p.wait_for_timeout(1500)
p.evaluate("()=>{run(()=>{checklistWriteRule(data,'d0',{title:'수익화 핵심',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:0,archived:false})});checklistFold.daily=false;phoneSeg.today='day';setPhoneTab('today');renderAll()}"); p.wait_for_timeout(500)
ok('휴대폰: 줄에는 숨김',p.evaluate("[...document.querySelectorAll('.today-pomo')].every(n=>!n.getClientRects().length)")); p.locator('[data-checklist-id=d0] .phone-more').evaluate("n=>n.click()"); p.wait_for_timeout(300); p.locator('#phone-sheet button',has_text='포모도로').first.click(); p.wait_for_timeout(600); p.screenshot(path=S+'tp_phone.png'); ok('휴대폰: 메뉴에서 열림',p.evaluate("!!pomoSession&&pomoDeskOpen&&document.querySelector('.pomo-time')?.getClientRects().length>0"))
finish()
