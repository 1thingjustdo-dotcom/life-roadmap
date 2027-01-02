"""알림: 시간 배정과 나란히, 캘린더·오늘 할 일·체크리스트·창고에서 정하고 두 기기로 보낼 목록이 서버에 간다."""
from lib import *
from lib import _route
FAKE="""(()=>{const sub={endpoint:'https://fcm.googleapis.com/fcm/send/'+(navigator.userAgent.includes('Mobile')?'phone':'pc'),options:{},toJSON(){return {endpoint:this.endpoint,keys:{p256dh:'BCVxsr7N_eNgVRqvHtD0zTZsEc6-VV-JvLexhqUzORcxaOzi6-AYWXvTBHm4bjyPjs7Vd8pZGH6SRpkNtoIAiw4',auth:'BTBZMqHH6r4Tts7J_aSIgg'}}},unsubscribe(){window.__off=1;return Promise.resolve(true)}};
let on=null;const reg={pushManager:{getSubscription:()=>Promise.resolve(on),subscribe:o=>{window.__sub=o;on=sub;return Promise.resolve(sub)}}};
Object.defineProperty(navigator,'serviceWorker',{configurable:true,value:{register:u=>{window.__sw=u;return Promise.resolve(reg)},ready:Promise.resolve(reg),getRegistration:()=>Promise.resolve(reg),addEventListener:(t,f)=>window.__msg=f}});
window.PushManager=function(){};let p=localStorage.getItem('fakeperm')||'default';window.Notification=function(){};Object.defineProperty(Notification,'permission',{get:()=>p});Notification.requestPermission=()=>{p=window.__deny?'denied':'granted';localStorage.setItem('fakeperm',p);return Promise.resolve(p)}})()"""
cx.add_init_script(FAKE); D='#detail-drawer '; T=D+'.detail-time '; R=D+'.detail-remind '
def unfold(p=pg):
    g=p.locator(R+'.remind-toggle[aria-expanded=false]')
    if g.count(): g.first.click(); p.wait_for_timeout(200)
def chip(t,p=pg): unfold(p); return p.locator(R+'.remind-chip',has_text=t).first
plan=lambda:pg.evaluate("reminderPlan(data).map(x=>[x.title,x.body,new Date(x.at).toLocaleString('sv').slice(0,16),x.open])")
shut=lambda:(pg.evaluate("closeDetail()"),pg.wait_for_timeout(200)); items=lambda:[x for x in st('/../__state')['items'] if not x['sent']] if 0 else [x for x in json.load(urllib.request.urlopen(U+'/__state'))['items'] if not x['sent']]
pg.goto(O+'/'); pg.wait_for_timeout(1500)
tomo=pg.evaluate("M.shift(M.today(),1)"); day2=pg.evaluate("M.shift(M.today(),2)")
pg.evaluate("""()=>{data.settings.focusMode=true;data.settings.calHidden=false;data.settings.calView='week';const t=M.shift(M.today(),1);window.T1=t;for(const x of ['알림 할 일','시간 없는 일'])addUncategorizedToday(data,M.today(),x);M.addTask(data,defaultTaskCat(),'창고 일');
 checklistWriteRule(data,'c1',{title:'매일 스트레칭',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:1,archived:false});M.calSet(data,{date:t,start:840,end:900,title:'치과'});run(()=>{})}"""); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1500)
ok('켜기 전에는 표시 없음',pg.locator('.cal-bell,.has-alarm').count()==0)
# calendar
pg.evaluate("openCalendarItem(data.calendarEvents.find(v=>v.title==='치과').id)"); pg.wait_for_timeout(500)
ok('시간과 알림이 따로',pg.locator(T).count()==1 and pg.locator(R).count()==1 and pg.locator(T).evaluate("n=>getComputedStyle(n).borderLeftColor")!=pg.locator(R).evaluate("n=>getComputedStyle(n).borderLeftColor"))
pg.screenshot(path=S+'rm0.png')
chip('10분 전').click(); pg.wait_for_timeout(300); chip('하루 전').click(); pg.wait_for_timeout(300)
p=plan(); ok('10분 전',[x for x in p if x[2]==tomo+' 13:50' and x[0]=='치과' and '10분 뒤 시작' in x[1]],p); ok('지난 시각은 빼고, 남은 것만',all(x[2]>pg.evaluate("new Date().toLocaleString('sv').slice(0,16)") for x in p),p)
sat=pg.evaluate("new Date(M.today()+'T12:00').getDay()===6") # on a Saturday tomorrow is on the next week's page
if sat: pg.evaluate("calNav(1)"); pg.wait_for_timeout(300)
ok('캘린더에 종 표시',pg.locator('#calendar .cal-event .cal-bell').count()==1)
if sat: pg.evaluate("calNav(-1)"); pg.wait_for_timeout(300)
pg.locator(T+'[aria-label="시작 시간"]').select_option('960'); pg.wait_for_timeout(400); ok('일정을 옮기면 알림도',[x for x in plan() if x[2]==tomo+' 15:50'],plan())
chip('직접 정하기').click(); pg.locator(R+'[aria-label="알림 날짜"]').fill(day2); pg.locator(R+'[aria-label="알림 시각"]').fill('08:30'); pg.screenshot(path=S+'rm1.png'); pg.locator(R+'.remind-custom .primary').click(); pg.wait_for_timeout(300)
ok('직접 정한 날짜와 시각',[x for x in plan() if x[2]==day2+' 08:30'],plan()); ok('정한 것이 보임',pg.locator(R+'.remind-pill',has_text='08:30').count()==1)
pg.locator(R+'.remind-pill',has_text='08:30').locator('button').click(); pg.wait_for_timeout(200); ok('지우기',pg.locator(R+'.remind-pill',has_text='08:30').count()==0 and pg.locator(R+'.remind-pill',has_text='10분 전').count()==1)
# this device
ok('이 기기는 아직',pg.locator(R+'.remind-enable').count()==1); pg.evaluate("window.__deny=1"); pg.locator(R+'.remind-enable').click(); pg.wait_for_timeout(300); ok('막으면 푸는 법 안내','허용' in pg.inner_text(R+'.remind-note'))
pg.evaluate("()=>{window.__deny=0;Notification.requestPermission()}"); pg.evaluate("remindEnable()"); pg.wait_for_timeout(900); ok('이 기기에서 받기',pg.evaluate("window.__sw==='/sw.js'&&window.__sub.userVisibleOnly&&window.__sub.applicationServerKey.length===65&&remindHere()"),pg.evaluate("remindNote")); ok('받는 기기 표시','1대' in pg.inner_text(R+'.remind-device'))
shut(); got=wait(lambda:[x for x in items() if x['title']=='치과' and '#' not in x['id']],12); ok('서버에 알림 시각이 감',bool(got) and abs(got[-1]['at']-pg.evaluate("t=>new Date(t+'T15:50').getTime()",tomo))<1000,items())
# today: time first, then reminder
TD=lambda t:pg.locator('#today .today-task-row',has_text=t)
TD('알림 할 일').locator('.note-btn').click(); pg.wait_for_timeout(300); ok('시간이 없으면 몇 분 전은 잠김',chip('10분 전').is_disabled() and chip('직접 정하기').is_enabled())
pg.locator(T+'[aria-label="일정 날짜"]').fill(tomo); pg.locator(T+'[aria-label="시작 시간"]').select_option('600'); pg.locator(T+'button',has_text='시간 배정').click(); pg.wait_for_timeout(400); ok('배정하면 풀림',chip('1시간 전').is_enabled()); chip('1시간 전').click(); pg.wait_for_timeout(300); ok('할 일 알림',[x for x in plan() if x[0]=='알림 할 일' and x[2]==tomo+' 09:00'],plan())
pg.locator(T+'.when-more').click(); pg.locator(T+'button',has_text='시간 배정 해제').click(); pg.wait_for_timeout(400); ok('시간을 풀면 울리지 않음',not [x for x in plan() if x[0]=='알림 할 일'] and '배정하면 울립니다' in pg.inner_text(R),pg.inner_text(R)); shut()
TD('시간 없는 일').locator('.note-btn').click(); pg.wait_for_timeout(300); chip('직접 정하기').click(); pg.locator(R+'[aria-label="알림 날짜"]').fill(tomo); pg.locator(R+'[aria-label="알림 시각"]').fill('07:00'); pg.locator(R+'.remind-custom .primary').click(); pg.wait_for_timeout(300); shut()
ok('시간 배정 없이 알림만',[x for x in plan() if x[0]=='시간 없는 일' and x[2]==tomo+' 07:00'] and pg.evaluate("!data.calendarEvents.some(v=>calTitle(v)==='시간 없는 일')")); ok('목록에 주황 점',TD('시간 없는 일').locator('.note-btn.has-alarm').count()==1)
pg.evaluate("()=>run(()=>{const t=data.tasks.find(x=>x.title==='시간 없는 일');M.setExecutionOutcome(data,data.executions.find(e=>e.taskId===t.id).id,'success')})"); ok('끝낸 일은 울리지 않음',not [x for x in plan() if x[0]=='시간 없는 일'])
# checklist: this day or every day
pg.evaluate("openChecklistWhen('c1',M.today())"); pg.wait_for_timeout(400); chip('매일').click(); pg.wait_for_timeout(200); chip('직접 정하기').click(); pg.locator(R+'[aria-label="알림 시각"]').fill('06:10'); pg.screenshot(path=S+'rm2.png'); pg.locator(R+'.remind-custom .primary').click(); pg.wait_for_timeout(300)
n=[x for x in plan() if x[0]=='매일 스트레칭']; ok('체크리스트는 매일',29<=len(n)<=30 and all(x[2].endswith('06:10') for x in n),len(n)); pg.evaluate("()=>run(()=>checklistSetOutcome(data,'c1',M.today(),'success'))"); ok('오늘 끝냈으면 오늘만 빠짐',not [x for x in plan() if x[0]=='매일 스트레칭' and x[2].startswith(pg.evaluate("M.today()"))]); shut()
pg.evaluate("()=>run(()=>{const v=scheduleChecklistCalendar(data,'c1',T1,700,730);reminderWrite(data,'check:c1|'+T1,{before:[10]});scheduleChecklistCalendar(data,'c1',M.shift(T1,1),700,730,false,v.id)})"); ok('체크리스트 일정을 다른 날로 옮기면 알림도',[x for x in plan() if x[2]==day2+' 11:30'],[x for x in plan() if '분 뒤' in x[1]])
# repeat and new appointment
pg.evaluate("calDialog({date:T1,start:480,end:510})"); pg.wait_for_timeout(300); pg.fill('#dialog .cal-title-edit','매일 회의'); pg.locator('#dialog .cal-meta-repeat').select_option('daily'); pg.locator('#dialog [aria-label="알림"]').select_option('10'); pg.screenshot(path=S+'rm3.png'); pg.click('#dialog .primary'); pg.wait_for_timeout(500)
n=[x for x in plan() if x[0]=='매일 회의']; ok('새 일정 창에서, 반복할 때마다',len(n)>=28 and all(x[2].endswith('07:50') for x in n),len(n))
pg.evaluate("()=>openCalendarItem(data.calendarEvents.find(v=>v.title==='매일 회의').id)"); pg.wait_for_timeout(300); ok('알림을 누르면 아직 안 만들어진 날도 열림',pg.evaluate("k=>{closeDetail();openReminder(k);const v=detailTarget&&detailWhen(detailTarget)?.event;return v?.date}",n[20][3])==n[20][2][:10],n[20]); ok('반복 전체가 골라져 있음',chip('반복할 때마다').get_attribute('aria-pressed')=='true'); shut()
# settings, hide, test
pg.evaluate("reminderDialog()"); pg.wait_for_timeout(700); ok('알림 설정: 기기와 다가오는 알림',pg.locator('.remind-mine').count()==1 and pg.locator('.remind-open').count()>=3); pg.locator('.remind-actions button',has_text='시험').click(); wait(lambda:pg.locator('.remind-ok').count()); ok('시험 알림',pg.locator('.remind-ok').count()==1); ok('빈 글자 없음','null' not in pg.inner_text('.remind-settings')); pg.screenshot(path=S+'rm4.png')
pg.locator('.remind-hide input').check(); pg.evaluate("close()"); ok('제목 숨기기',bool(wait(lambda:items() and all(x['title']=='로드맵 알림' for x in items()),12)),[x['title'] for x in items()][:4]); pg.evaluate("()=>run(()=>strategyWrite(data,'reminderHide',false))")
# a tap on the notification
key=pg.evaluate("'event:'+data.calendarEvents.find(v=>v.title==='치과').id"); pg.evaluate("k=>window.__msg({data:{remind:k}})",key); pg.wait_for_timeout(400); ok('알림을 누르면 그 일정이 열림',pg.input_value(D+'.detail-title-editor')=='치과'); shut()
pg.evaluate("()=>run(()=>{data.calendarEvents=data.calendarEvents.filter(v=>v.title!=='치과')})"); ok('지운 일정은 울리지 않음',not [x for x in plan() if x[0]=='치과']); pg.keyboard.press('Control+z'); pg.wait_for_timeout(300); ok('되돌리면 알림도',bool([x for x in plan() if x[0]=='치과']))
t=pg.evaluate("(()=>{const t=performance.now();for(let i=0;i<10;i++)reminderPlan(data);return (performance.now()-t)/10})()"); ok('계산이 가벼움',t<60,t)
# ring again: on for two more by default, changed in the card
pg.evaluate("k=>openReminder(k)",key); pg.wait_for_timeout(300); unfold(); g=pg.locator('.remind-again'); ok('다시 알림 기본 2번',g.locator('[aria-pressed=true]').inner_text()=='2번 더'); pg.screenshot(path=S+'rm-again.png'); g.get_by_role('button',name='5번 더').click(); pg.wait_for_timeout(200); ok('5번으로',pg.evaluate("k=>reminderEntry(data,k).again",key)==5 and pg.evaluate("()=>reminderList(data).some(x=>x.id.endsWith('#5/5'))")); g.get_by_role('button',name='한 번만').click(); pg.wait_for_timeout(200); ok('한 번만',pg.evaluate("()=>!reminderList(data).some(x=>x.id.includes('#')&&x.title==='치과')")); g.get_by_role('button',name='2번 더').click(); pg.wait_for_timeout(200); pg.evaluate("closeDetail()")
# the whole road with the page left open: set, come due, the page sends its list again, the minute run arrives
pg.evaluate("()=>{window.__at=Date.now()+5000;const t=new Date(window.__at);run(()=>{const v=M.calSet(data,{date:M.today(),start:600,end:630,title:'곧 울릴 일정'});reminderWrite(data,'event:'+v.id,{before:[0]})});window.__plan=reminderPlan;reminderPlan=(d,now,days,grace)=>{const l=window.__plan(d,now,days,grace).filter(x=>x.title!=='곧 울릴 일정');if(window.__at>(now??Date.now()))l.unshift({id:'event:soon@'+window.__at,at:window.__at,title:'곧 울릴 일정',body:'지금 시작',open:'list'});return l};reminderQueue(0)}"); ok('곧 울릴 알림이 서버에',bool(wait(lambda:[x for x in items() if x['title']=='곧 울릴 일정'],6)))
before=len(json.load(urllib.request.urlopen(U+'/__state'))['pushes']); pg.wait_for_timeout(5500); pg.evaluate("reminderQueue(0)"); pg.wait_for_timeout(900); st('?minute=1'); ok('로드맵이 열려 있어도 울림',len(json.load(urllib.request.urlopen(U+'/__state'))['pushes'])==before+1); pg.evaluate("reminderPlan=window.__plan;run(()=>{data.calendarEvents=data.calendarEvents.filter(v=>v.title!=='곧 울릴 일정')})")
# dark and phone
pg.evaluate("k=>{data.settings.theme='dark';run(()=>{});openReminder(k)}",key); pg.wait_for_timeout(500); pg.screenshot(path=S+'rm5.png'); pg.evaluate("()=>{closeDetail();data.settings.theme='light';run(()=>{})}"); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1500)
c2=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR',user_agent='Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 Chrome/140 Mobile Safari/537.36'); c2.route('**/*',_route); c2.add_init_script(FAKE); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e)))
keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage).filter(([k])=>!/push|fakeperm/.test(k)))"); p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); p2.goto(O+'/?remind='+urllib.request.quote(key)); p2.wait_for_timeout(2500)
ok('휴대폰에서 알림을 눌러 열기',p2.evaluate("!!detailTarget||!!mobileMemoTarget") and 'remind=' not in p2.url,p2.url)
p2.evaluate("k=>{if(document.body.classList.contains('mobile-screen-locked'))document.body.classList.remove('mobile-screen-locked');closeMobileMemoReader?.();closeDetail();openReminder(k)}",key); p2.wait_for_timeout(600); unfold(p2); p2.locator(R+'.remind-enable').scroll_into_view_if_needed(); p2.screenshot(path=S+'rm6.png'); z=p2.evaluate("(()=>{const d=document.querySelector('#detail-drawer .detail-body');return [d.scrollWidth,d.clientWidth]})()"); ok('휴대폰에서 넘치지 않음',z[0]<=z[1]+1,z)
p2.locator(R+'.remind-enable').tap(); p2.wait_for_timeout(1000); ok('휴대폰도 받기: 기기 2대',p2.evaluate("remindInfo.devices.map(x=>x.name).join()")=='PC · 크롬,휴대폰 · 크롬' or p2.evaluate("remindInfo.devices.length")==2,p2.evaluate("JSON.stringify(remindInfo)"))
finish()
