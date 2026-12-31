"""우선순위 기준: TODAY 맨 위의 큰 칸, 글씨를 눌러 바로 수정, 순위는 그대로."""
from lib import *
from lib import _route
pg.goto(O+'/'); pg.wait_for_timeout(1200)
C='가나다 라마바를 가장 빠르게 늘리는 행동을 먼저 하고 나머지는 그 뒤에 하기'
get=lambda p=pg:p.evaluate("todayPriorityState(data,M.today())")
pg.evaluate("()=>{for(let i=0;i<3;i++)addUncategorizedToday(data,M.today(),'할 일 '+i);run(()=>{})}"); pg.wait_for_timeout(300)
box=pg.locator('.criterion-box'); ok('one box',box.count()==1,box.count())
ok('empty box says what to do',box.locator('.criterion-text').inner_text()=='눌러서 기준 적기')
box.locator('.criterion-text').click(); pg.keyboard.type(C); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
ok('Enter saves',get()['criterion']==C,get()); ok('shown',box.locator('.criterion-text').inner_text()==C)
at=lambda s,p=pg:p.locator(s).first.bounding_box()
ok('above both lists',at('.criterion-box')['y']<min(at('#home-checklist-panel')['y'],at('#today')['y']))
size=lambda s,p=pg:p.evaluate("s=>parseFloat(getComputedStyle(document.querySelector(s)).fontSize)",s)
ok('larger than the list words',size('.criterion-text')>=16,size('.criterion-text'))
full="()=>{const n=document.querySelector('.criterion-text');return n.scrollWidth<=n.clientWidth+1&&n.scrollHeight<=n.clientHeight+1}"
ok('nothing cut',pg.evaluate(full))
pg.evaluate("()=>run(()=>{const d=M.today(),ids=todayPriorityEntries(data,d).map(e=>e.id);todayPrioritySet(data,d,todayPriorityState(data,d).criterion,[ids[1],ids[0]])})"); pg.wait_for_timeout(300); rank=get()['ranked']
box.locator('.criterion-text').click(); h=at('.criterion-box')['height']; pg.keyboard.type(' 끝'); pg.locator('header').first.click(position={'x':250,'y':10}); pg.wait_for_timeout(400)
ok('leaving the box saves',get()['criterion']==C+' 끝',get()['criterion']); ok('ranking stays',len(rank)==2 and get()['ranked']==rank,get()['ranked'])
box.locator('.criterion-text').click(); pg.keyboard.type('버릴 말'); pg.keyboard.press('Escape'); pg.wait_for_timeout(300); ok('Esc cancels',get()['criterion']==C+' 끝' and box.locator('.criterion-text').inner_text()==C+' 끝')
box.locator('.criterion-text').click(); pg.keyboard.press('Control+A'); pg.keyboard.press('Delete'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300); ok('empty words do not erase it',get()['criterion']==C+' 끝')
box.locator('.criterion-text').click(); pg.keyboard.type('쓰는 중'); pg.evaluate("renderAll()"); pg.wait_for_timeout(400); e=pg.locator('.criterion-edit'); ok('a repaint does not eat the typing','쓰는 중' in (e.input_value() if e.count() else get()['criterion']))
if e.count(): e.focus(); pg.keyboard.press('Escape')
box.locator('.criterion-rank').click(); pg.wait_for_timeout(300); ok('ranking window opens',pg.locator('.today-priority-dialog').count()==1); pg.screenshot(path=S+'criterion_dialog.png'); pg.keyboard.press('Escape')
pg.evaluate("()=>run(()=>{data.settings.theme='dark'})"); pg.wait_for_timeout(500); pg.screenshot(path=S+'criterion_dark.png'); ok('dark: nothing cut',pg.evaluate(full))
pg.evaluate("()=>run(()=>{data.settings.theme='light'})"); pg.wait_for_timeout(300)
keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage))")
c2=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e)))
p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); p2.goto(O+'/'); p2.wait_for_timeout(1500); p2.screenshot(path=S+'criterion_phone.png')
ok('phone: whole words shown',p2.evaluate(full) and size('.criterion-text',p2)>=16)
if p2.evaluate("document.body.classList.contains('mobile-screen-locked')"): p2.evaluate("document.body.classList.remove('mobile-screen-locked')")
p2.locator('.criterion-text').tap(); p2.wait_for_timeout(200); ok('phone: tap to edit',p2.locator('.criterion-edit').count()==1)
finish()
