"""캘린더: 분류 바로 바꾸기(색 막대, 이름표, 메모 창), 며칠씩 보기와 오늘 자리, T, 날짜 골라 비우기, 지난 미완료 숨김."""
from lib import *
from lib import _route
pg.set_viewport_size({'width':1428,'height':1000}); pg.goto(O+'/'); pg.wait_for_timeout(1200)
pg.evaluate("""()=>run(()=>{const t=M.today(),put=(date,start,title)=>M.calSet(data,{date,start,end:start+60,title});put(t,600,'치과');
 const r=put(t,720,'산책');M.createRoutine(data,r,{freq:'daily',days:[],until:''});const k=M.addTask(data,defaultTaskCat(),'글 한 편'),e=M.assign(data,k.id,t);M.calSet(data,{execId:e.id,date:t,start:840,end:900});
 put(M.shift(t,-1),600,'지난 일');put(M.shift(t,-1),660,'지난 완료').doneAt=Date.now()-86400000;put(M.shift(t,-2),600,'그제 일');put(M.shift(t,1),600,'내일 일')})""")
pg.keyboard.press('3'); pg.wait_for_timeout(700); pg.keyboard.press('q'); pg.wait_for_timeout(500)
goals=pg.evaluate("()=>categoryAll(data).filter(g=>g.title.trim()).slice(0,3).map(g=>[g.id,g.title])")
life="t=>{const v=data.calendarEvents.find(x=>x.date===M.today()&&calTitle(x)===t);return calendarLife(data,v).categoryId}"; ev=lambda t:pg.locator('.cal-track .cal-event',has_text=t).first
pg.screenshot(path=S+"cl-0.png")
# the label in the calendar
ev('치과').locator('button.cal-category-badge').click(); pg.wait_for_timeout(250); pick=pg.locator('select.cal-life-pick'); ok('이름표를 누르면 분류 목록',pick.count()==1); pg.screenshot(path=S+'cl-pick.png')
pick.select_option('goal:'+goals[0][0]); pg.wait_for_timeout(300); ok('일정 분류 저장',pg.evaluate(life,'치과')==goals[0][0]); ok('이름표에 새 분류',ev('치과').locator('.cal-category-badge').inner_text()==goals[0][1]); ok('고른 뒤 목록은 사라짐',pick.count()==0)
# the colour bar, and a repeating item changes on all of its days
pg.keyboard.press('w'); pg.wait_for_timeout(500); bx=ev('산책').bounding_box(); pg.mouse.click(bx['x']+6,bx['y']+12); pg.wait_for_timeout(250); ok('왼쪽 색 막대로도',pick.count()==1); pick.select_option('goal:'+goals[1][0]); pg.wait_for_timeout(300)
ok('반복 일정은 모든 날에',pg.evaluate("g=>data.calendarEvents.filter(v=>calTitle(v)==='산책').every(v=>v.lifeCategoryId===g)&&data.routines.every(r=>r.lifeCategoryId===g)",goals[1][0]))
pg.evaluate("()=>{selected=M.shift(selected,14);renderAll()}"); pg.wait_for_timeout(500); ok('나중에 생기는 날에도',pg.evaluate("g=>{const l=data.calendarEvents.filter(v=>v.date===selected&&calTitle(v)==='산책');return l.length===1&&l[0].lifeCategoryId===g}",goals[1][0])); pg.keyboard.press('t'); pg.wait_for_timeout(500); ok('T = 오늘',pg.evaluate("selected===M.today()"))
# the memo window: an event and a TODAY task
pg.evaluate("()=>openCalendarItem(data.calendarEvents.find(v=>v.title==='치과').id)"); pg.wait_for_timeout(400); f=pg.locator('#detail-drawer select.detail-life'); ok('메모 창에 분류',f.input_value()=='goal:'+goals[0][0]); pg.screenshot(path=S+'cl-memo.png'); f.select_option(''); pg.wait_for_timeout(300); ok('미분류로 되돌리기',pg.evaluate(life,'치과')==''); pg.evaluate("closeDetail()")
pg.evaluate("()=>openCalendarItem(data.calendarEvents.find(v=>v.execId).id)"); pg.wait_for_timeout(400); f.select_option('goal:'+goals[2][0]); pg.wait_for_timeout(300); pg.evaluate("closeDetail()"); pg.wait_for_timeout(300)
ok('할 일은 TODAY와 같은 분류',pg.evaluate("g=>todayLifeCategory(data,data.tasks.find(t=>t.title==='글 한 편')).categoryId===g",goals[2][0]) and pg.evaluate(life,'글 한 편')==goals[2][0])
# TODAY: the bar grows under the mouse and opens the list
pg.wait_for_timeout(300); row=pg.locator('#today .checklist-row:visible',has_text='글 한 편').first
if row.count(): row.hover(); pg.wait_for_timeout(250); w=row.locator('.weekly-category-field').evaluate("n=>n.getBoundingClientRect().width"); ok('TODAY 색 막대를 누를 만한 너비',w>=9,w); pg.screenshot(path=S+'cl-today.png')
pg.evaluate("()=>{const real=Date,at=new real();at.setHours(12,0,0,0);const gap=at-real.now();window.Date=class extends real{constructor(...v){v.length?super(...v):super(real.now()+gap)}static now(){return real.now()+gap}}}")
# TODAY steps back where the calendar has the time, and the item that is on now stands out
pg.mouse.move(5,5); pg.evaluate("()=>run(()=>{const t=new Date(),m=Math.min(1380,t.getHours()*60+t.getMinutes()),d=M.today();for(const [n,a,z] of [['지금 할 일',Math.max(0,m-10),m+20],['시간 없는 일',0,0]]){const k=M.addTask(data,defaultTaskCat(),n),e=M.assign(data,k.id,d);if(z)M.calSet(data,{execId:e.id,date:d,start:a,end:z})}const v=data.calendarEvents.find(x=>calTitle(x)==='글 한 편');v.start=1200;v.end=v.start+60})"); pg.wait_for_timeout(400)
cls=lambda t:pg.locator('#today .checklist-row',has_text=t).first.get_attribute('class'); ok('캘린더에 넣은 일은 흐리게','is-planned' in cls('글 한 편').split(),cls('글 한 편')); ok('지금 할 일은 또렷하게','is-planned-now' in cls('지금 할 일').split()); ok('시간 없는 일은 그대로','is-planned' not in cls('시간 없는 일')); pg.screenshot(path=S+'cl-dim.png')
move="([a,z])=>run(()=>{const v=data.calendarEvents.find(x=>calTitle(x)==='글 한 편');v.start=a;v.end=z})"
pg.evaluate(move,[600,660]); pg.wait_for_timeout(300); c=cls('글 한 편').split(); ok('시간이 지나도 못 했으면 다시 또렷하게','is-planned' not in c and 'is-planned-late' in c,c); pg.screenshot(path=S+'cl-late.png')
pg.evaluate(move,[1200,1260]); pg.wait_for_timeout(300); c=cls('글 한 편').split(); ok('뒤로 옮기면 다시 흐리게','is-planned' in c and 'is-planned-late' not in c,c)
pg.locator('#today .today-tasks-heading .checklist-view-settings').click(); pg.get_by_role('menuitemcheckbox',name='캘린더에 넣은 일 흐리게').click(); pg.wait_for_timeout(200); ok('끌 수 있음',pg.locator('#today .is-planned,#today .is-planned-now').count()==0); pg.evaluate("setTodayDim('today',true)")
# the same for each checklist, each with its own switch
pg.evaluate("()=>{const d=M.today(),t=new Date(),m=Math.min(1380,t.getHours()*60+t.getMinutes()),far=1200;run(()=>{checklistWriteRule(data,'dx',{title:'매일 걷기',category:'',categoryId:'',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],archived:false},d);checklistWriteRule(data,'dy',{title:'시간 없는 습관',category:'',categoryId:'',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],archived:false},d);weeklyWriteRule(data,'wx',{title:'주간 정리',category:'',categoryId:'',source:'manual',unit:'count',target:1,archived:false},d);monthlyWriteRule(data,'mx',{title:'월간 결산',category:'',categoryId:'',source:'manual',unit:'count',target:1,archived:false},d)});run(()=>{scheduleChecklistCalendar(data,'dx',d,far,far+30);scheduleChecklistCalendar(data,weeklyCalendarId('wx'),d,far+30,far+60);scheduleChecklistCalendar(data,monthlyCalendarId('mx'),d,Math.max(0,m-5),m+30)});checklistFold.weekly=checklistFold.monthly=false;renderAll()}"); pg.wait_for_timeout(500)
at={'매일 걷기':'[data-checklist-id=dx]','시간 없는 습관':'[data-checklist-id=dy]','주간 정리':'[data-weekly-id=wx]','월간 결산':'[data-monthly-id=mx]'}
op=lambda t:(pg.locator('#upper .checklist-row'+at[t]) if t in at else pg.locator('#today .checklist-row',has_text=t)).first.evaluate("n=>[n.classList.contains('is-planned'),n.classList.contains('is-planned-now'),+getComputedStyle(n).opacity]")
ok('일간도 흐리게',op('매일 걷기')==[True,False,.38],op('매일 걷기')); ok('주간도 흐리게',op('주간 정리')==[True,False,.38],op('주간 정리')); ok('월간은 지금 할 일로',op('월간 결산')==[False,True,1],op('월간 결산')); ok('시간 없는 습관은 그대로',op('시간 없는 습관')==[False,False,1]); pg.evaluate("document.body.classList.add('dark')"); pg.wait_for_timeout(100); ok('다크모드는 조금 더 흐리게',op('매일 걷기')[2]==.32,op('매일 걷기')); pg.evaluate("document.body.classList.remove('dark')"); pg.wait_for_timeout(100); pg.screenshot(path=S+'cl-dim2.png')
for kind,name in (('daily','매일 걷기'),('weekly','주간 정리')):
    pg.locator(f'#upper [data-checklist-kind={kind}] .checklist-view-settings').click(); pg.wait_for_timeout(150); m=pg.locator('#checklist-view-menu'); ok(kind+' 메뉴 글자가 잘리지 않음',m.evaluate("n=>n.scrollWidth<=n.clientWidth&&[...n.querySelectorAll('button,.checklist-menu-label')].every(x=>x.scrollWidth<=x.clientWidth)")); pg.screenshot(path=S+'cl-menu.png'); m.get_by_role('menuitemcheckbox').click(); pg.wait_for_timeout(150); ok(kind+'만 따로 끄기',op(name)[2]==1 and op('글 한 편')[2]==.38)
pg.evaluate("checklistLiveTick(true)"); pg.wait_for_timeout(200); ok('새로 그려도 유지',op('매일 걷기')[2]==1); pg.evaluate("()=>{todayDim={};paintTodayPlan()}")
# new event
pg.evaluate("calDialog({start:960,end:990})"); pg.wait_for_timeout(300); d=pg.locator('#dialog'); d.locator('.cal-title-edit').fill('장보기'); d.get_by_label('분류').select_option('goal:'+goals[0][0]); pg.screenshot(path=S+'cl-new.png'); d.get_by_role('button',name='저장').click(); pg.wait_for_timeout(300); ok('새 일정의 분류',pg.evaluate(life,'장보기')==goals[0][0])
# a few days side by side
pg.keyboard.press('r'); pg.wait_for_timeout(500); cols=lambda:pg.evaluate("()=>[...document.querySelectorAll('#calendar .cal-day-head .cal-day-number')].map(n=>+n.textContent)"); days=lambda a,n:pg.evaluate("([a,n])=>Array.from({length:n},(_,i)=>+M.shift(M.today(),a+i).slice(8))",[a,n])
ok('R = 3일, 오늘이 왼쪽',cols()==days(0,3),cols()); pg.locator('.cal-span').get_by_label('하루 늘리기').click(); pg.wait_for_timeout(300); ok('4일',cols()==days(0,4),cols())
t=pg.locator('.cal-span-track').bounding_box(); pg.mouse.move(t['x']+10,t['y']+10); pg.mouse.down(); pg.mouse.move(t['x']+45,t['y']+10,steps=4); pg.mouse.up(); pg.wait_for_timeout(300); ok('끌어서 오늘을 둘째 칸으로',cols()==days(-1,4),cols()); pg.screenshot(path=S+'cl-span.png')
pg.locator('.cal-span-track').focus(); pg.keyboard.press('ArrowRight'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(300); ok('화살표로 맨 오른쪽',cols()==days(-3,4),cols()); pg.evaluate("document.activeElement.blur()"); pg.evaluate("calNav(1)"); pg.wait_for_timeout(300); ok('다음은 나흘 뒤',cols()==days(1,4),cols()); pg.keyboard.press('t'); pg.wait_for_timeout(300)
# hide what was never checked
seen=lambda:pg.evaluate("()=>[...document.querySelectorAll('#calendar .cal-track strong')].map(n=>n.textContent)"); ok('지난 일이 보임','지난 일' in seen() and '그제 일' in seen()); pg.get_by_label('지난 미완료 숨김').check(); pg.wait_for_timeout(300); l=seen(); ok('지난 미완료만 숨김','지난 일' not in l and '지난 완료' in l and '치과' in l,l); pg.get_by_label('지난 미완료 숨김').uncheck(); pg.wait_for_timeout(200)
# clear chosen days
pg.get_by_label('캘린더 비우기').click(); pg.wait_for_timeout(300); d=pg.locator('.cal-clear'); ok('처음에는 보고 있는 날',d.locator('.cal-clear-day[aria-pressed=true]').count()==1)
for back in (1,2):
    lab=pg.evaluate("n=>calDateLabel(M.shift(M.today(),-n))",back); btn=d.locator(f'.cal-clear-day[aria-label^="{lab} "]')
    if not btn.count(): d.get_by_label('이전 주').click(); btn=d.locator(f'.cal-clear-day[aria-label^="{lab} "]')
    btn.click()
lab=pg.evaluate("()=>calDateLabel(M.today())"); btn=d.locator(f'.cal-clear-day[aria-label^="{lab} "]')
if not btn.count(): d.get_by_label('다음 주').click()
btn.click(); pg.wait_for_timeout(150); pg.screenshot(path=S+'cl-clear.png'); n=pg.evaluate("data.calendarEvents.length"); gone=pg.evaluate("()=>data.calendarEvents.filter(v=>[1,2].some(k=>v.date===M.shift(M.today(),-k))).length"); ok('고른 날의 수를 알려 줌',f'2일, {gone}개' in d.inner_text(),d.inner_text()[:300])
pg.locator('#dialog').get_by_role('button',name='비우기',exact=True).click(); pg.wait_for_timeout(300); ok('고른 날만 비움',pg.evaluate("data.calendarEvents.length")==n-gone and '치과' in seen() and '지난 일' not in seen()); pg.keyboard.press('Control+z'); pg.wait_for_timeout(400); ok('되돌리기',pg.evaluate("data.calendarEvents.length")==n)
# phone
c2=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e))); p2.goto(O+'/'); p2.wait_for_timeout(1500)
p2.evaluate("setPhoneTab('calendar')"); p2.wait_for_timeout(500); p2.locator('.cal-view button',has_text='3일').click(); p2.wait_for_timeout(500); ok('휴대폰에서 며칠씩',p2.locator('#calendar .cal-track').count()==3); ok('휴대폰 윗줄이 넘치지 않음',p2.evaluate("()=>{const n=document.querySelector('#calendar .cal-tools');return n.scrollWidth<=n.clientWidth+1}")); p2.screenshot(path=S+'cl-phone.png')
finish()
