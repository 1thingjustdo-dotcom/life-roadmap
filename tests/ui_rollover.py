"""Unfinished tasks stay in TODAY on the next day by themselves, also while the server cannot save (V5.66)."""
from lib import *
from lib import _route
def open_page(p):
    p.goto(O+'/'); p.wait_for_timeout(1500)
def leave(p,name):
    # A task left unfinished yesterday, and a page that was last open yesterday.
    p.evaluate("""n=>{const y=M.shift(M.today(),-1);M.assign(data,M.addTask(data,data.categories[0].id,n).id,y);data.autoRolloverDay=y;save()}""",name)
def day(p,name): return p.evaluate("n=>{const t=data.tasks.find(t=>t.text===n||t.title===n);const e=data.executions.find(e=>e.taskId===t?.id);return e?.date===M.today()?'today':e?.date||'none'}",name)
def until(p,f,t):
    e=time.time()+t
    while time.time()<e:
        if f(): return True
        p.wait_for_timeout(300)
    return False
open_page(pg); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1500)
pg.evaluate("()=>{const y=M.shift(M.today(),-1),e=M.assign(data,M.addTask(data,data.categories[0].id,'어제 끝낸 일').id,y);const x=data.executions[data.executions.length-1];x.doneAt=new Date().toISOString();save()}")
leave(pg,'어제 남은 일')
ok('평소: 어제 남은 일이 저절로 오늘에 남음',until(pg,lambda:day(pg,'어제 남은 일')=='today',20),day(pg,'어제 남은 일'))
ok('끝낸 일은 어제 기록에 그대로',day(pg,'어제 끝낸 일')!='today')
until(pg,lambda:pg.evaluate("cloudStatus")=='저장 완료',20)
# a second device with the same records
c2=b.new_context(viewport={'width':1200,'height':900},timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e)))
leave(pg,'저장 멈춘 날 남은 일'); st('?dbdown=1')
keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage))")
t0=time.time(); pg.wait_for_timeout(9000); ok('잠깐 끊긴 정도로는 옮기지 않음',day(pg,'저장 멈춘 날 남은 일')!='today')
ok('저장이 멈춰도 오늘에 남음',until(pg,lambda:day(pg,'저장 멈춘 날 남은 일')=='today',40),pg.evaluate("[cloudStatus,cloudBlocked,rolloverIdle(),data.autoRolloverDay]")); print('  걸린 시간 %.0f초'%(time.time()-t0))
p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); open_page(p2)
ok('다른 기기에서도 같음',until(p2,lambda:day(p2,'저장 멈춘 날 남은 일')=='today',50),p2.evaluate("[cloudStatus,cloudBlocked,rolloverIdle(),data.autoRolloverDay]"))
st('?dbdown=0')
f=lambda p:until(p,lambda:p.evaluate("cloudStatus")=='저장 완료',30)
pg.bring_to_front(); a=f(pg); p2.bring_to_front(); c=f(p2)
ok('다시 열리면 두 기기 모두 충돌 없이 저장',a and c and not pg.evaluate("cloudBlocked") and not p2.evaluate("cloudBlocked"),[pg.evaluate("[cloudStatus,cloudError]"),p2.evaluate("[cloudStatus,cloudError]")])
ok('같은 일이 두 번 생기지 않음',pg.evaluate("M.list(data,M.today()).length")==2==p2.evaluate("M.list(data,M.today()).length"),pg.evaluate("M.list(data,M.today()).length"))
pg.bring_to_front(); pg.evaluate("()=>{const y=M.shift(M.today(),-1);M.assign(data,M.addTask(data,data.categories[0].id,'x').id,y);save();todayPriorityDialog(M.today())}"); pg.wait_for_timeout(500)
ok('우선순위 창에 이월 버튼 없음','이월' not in pg.inner_text('#dialog')); pg.screenshot(path=S+'rollover.png')
finish()
