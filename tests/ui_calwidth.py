"""좁은 캘린더 칸에서도 일요일부터 토요일까지 잘리지 않고 모두 보임 (집중 모드, 세 칸)."""
from lib import *
pg.set_viewport_size({'width':1428,'height':1130}); pg.goto(O+'/'); pg.wait_for_timeout(1200)
pg.evaluate("""()=>{const rows=[];for(const day of [0,1,2,3,4,5,6])for(const [s,e,t] of [[510,560,'가나다 수업 준비'],[700,730,'운동'],[780,830,'라마바 글쓰기']])rows.push({key:'k'+day+'-'+s,day,start:s,end:e,title:t,actionType:'output'});
run(()=>{M.ttReplace(data,rows,M.today(),M.today())})}"""); pg.keyboard.press('3'); pg.wait_for_timeout(600)
if pg.get_by_role('button',name='중단기 큰 틀 펼치기').count(): pg.get_by_role('button',name='중단기 큰 틀 펼치기').first.click(); pg.wait_for_timeout(500)
fit="""()=>{const s=document.querySelector('#calendar .cal-scroll'),p=document.getElementById('calendar-panel').getBoundingClientRect(),last=[...document.querySelectorAll('#calendar .cal-track,#calendar .cal-day-head,#calendar .cal-month-cell')].reduce((m,n)=>Math.max(m,n.getBoundingClientRect().right),0);return [s.scrollWidth<=s.clientWidth+1&&last<=p.right+1,Math.round(p.width),s.scrollWidth,s.clientWidth]}"""
for w in (1900,1428,1280,1100,1000):
    pg.set_viewport_size({'width':w,'height':1000}); pg.wait_for_timeout(500)
    for v in ('week','month','day'):
        pg.evaluate("v=>calView(v)",v); pg.wait_for_timeout(350); r=pg.evaluate(fit); ok(f'{w} {v}',r[0],r)
        if w==1428 or w==1000: pg.screenshot(path=S+f'cw-{w}-{v}.png')
        if v=='week': print('PASS 너비',r)
pg.set_viewport_size({'width':1280,'height':1000}); pg.evaluate("()=>{run(()=>{M.calSet(data,{execId:null,date:M.today(),start:0,end:1440,allDay:true,title:'월 고정 비용 확인',actionType:'admin'});M.calSet(data,{execId:null,date:M.today(),start:1380,end:1430,allDay:false,title:'하루 마무리',actionType:'admin'})});calView('week')}"); pg.wait_for_timeout(600)
hit="n=>{const words=n.querySelector('.cal-event-main strong,.cal-event-name').getBoundingClientRect(),tools=[...n.querySelectorAll('.cal-check,.cal-tool-row>button')].map(x=>x.getBoundingClientRect());return [tools.length,tools.every(t=>t.top>=words.bottom-1||t.bottom<=words.top+1||t.right<=words.left+1||t.left>=words.right-1),tools.every((t,i)=>tools.every((u,j)=>i===j||t.right<=u.left+1||u.right<=t.left+1))]}"
def tools(name,loc,shot):
    loc.hover(position={'x':8,'y':6}); pg.wait_for_timeout(200); r=loc.evaluate(hit); ok(name+': 단추가 글자를 가리지 않음',r[0]>=2 and r[1] and r[2],r); pg.screenshot(path=S+shot)
    c=loc.locator('.cal-check'); bx=c.bounding_box(); by=loc.bounding_box(); pg.mouse.move(bx['x']+9,by['y']+6,steps=4); pg.mouse.move(bx['x']+9,bx['y']+9,steps=6); pg.wait_for_timeout(100)
    top=pg.evaluate("([x,y])=>document.elementFromPoint(x,y)?.className",[bx['x']+9,bx['y']+9]); ok(name+': 체크를 누를 수 있음',top=='cal-check',top); pg.mouse.move(700,20)
tools('종일 일정',pg.locator('.cal-month-event',has_text='월 고정').first,'ct-all.png')
tools('시간 일정',pg.locator('.cal-track .cal-event',has_text='운동').first,'ct-time.png')
tools('맨 아래 일정',pg.locator('.cal-track .cal-event',has_text='하루 마무리').first,'ct-last.png')
pg.evaluate("calView('month')"); pg.wait_for_timeout(500); tools('월간 일정',pg.locator('.cal-month-cell .cal-month-event',has_text='월 고정').first,'ct-month.png')
finish()
