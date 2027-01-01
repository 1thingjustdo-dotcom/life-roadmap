"""캘린더 항목의 단추: 한 줄로 가지런히, 마우스를 올리면 보임. 메모, 삭제, TODAY로 되돌리기, 포모도로."""
from lib import *
pg.set_viewport_size({'width':1428,'height':1000}); pg.goto(O+'/'); pg.wait_for_timeout(1200)
pg.evaluate("""()=>run(()=>{const d=M.today(),t=(n,s)=>{const k=M.addTask(data,defaultTaskCat(),n),e=M.assign(data,k.id,d);M.calSet(data,{execId:e.id,date:d,start:s,end:s+80})};t('글 한 편',600);t('자료 정리',840);const v=M.calSet(data,{date:d,start:960,end:990,title:'치과'});M.setDetail(data,M.calendarNoteKey(data,v),[M.memoTextPart('m1','보험증')]);
 const r=M.calSet(data,{date:d,start:1080,end:1140,title:'산책'});M.createRoutine(data,r,{freq:'daily',days:[],until:''});checklistWriteRule(data,'dx',{title:'매일 걷기',source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],archived:false},d);scheduleChecklistCalendar(data,'dx',d,1200,1260)})""")
pg.keyboard.press('3'); pg.wait_for_timeout(700); pg.keyboard.press('q'); pg.wait_for_timeout(500)
ev=lambda t:pg.locator('.cal-track .cal-event',has_text=t).first
seen=lambda t:ev(t).evaluate("n=>[...n.querySelectorAll('.cal-tool-row>button')].filter(x=>x.getClientRects().length).map(x=>x.className.match(/cal-(\\w+)-(button|arrow)/)[1])")
pg.mouse.move(5,5); pg.wait_for_timeout(150); ok('평소에는 숨고, 메모가 있으면 메모만',seen('글 한 편')==[] and seen('치과')==['memo'],(seen('글 한 편'),seen('치과')))
ev('글 한 편').hover(); pg.wait_for_timeout(150); ok('올리면 넷',seen('글 한 편')==['return','delete','pomo','memo'],seen('글 한 편')); q=ev('글 한 편').evaluate("n=>{const p=n.getBoundingClientRect(),l=[...n.querySelectorAll('.cal-tool-row>button')].map(x=>x.getBoundingClientRect());return [new Set(l.map(r=>Math.round(r.top))).size,new Set(l.map(r=>Math.round(r.height))).size,l.every(r=>r.top>=p.top-1&&r.bottom<=p.bottom+1&&r.right<=p.right),Math.abs((l[0].top+l[0].bottom-p.top-p.bottom)/2)]}"); ok('한 줄, 같은 크기, 가운데',q[0]==1 and q[1]==1 and q[2] and q[3]<2,q); pg.screenshot(path=S+'ct-wide.png')
ev('매일 걷기').hover(); pg.wait_for_timeout(100); ok('체크리스트는 되돌리기만',seen('매일 걷기')==['return','pomo','memo'],seen('매일 걷기'))
# memo
ev('치과').hover(); ev('치과').locator('.cal-memo-button').click(); pg.wait_for_timeout(300); ok('메모 열기',pg.input_value('#detail-drawer .detail-main')=='보험증'); pg.evaluate("closeDetail()")
# delete: an appointment, a to-do with its TODAY row, one day of a repeat
n=lambda:pg.evaluate("[data.calendarEvents.length,data.executions.length,data.routines.length]"); undo=lambda:(pg.keyboard.press('Control+z'),pg.wait_for_timeout(300))
a=n(); ev('치과').hover(); ev('치과').locator('.cal-delete-button').click(); pg.wait_for_timeout(300); ok('일정 삭제',ev('치과').count()==0 and n()[0]==a[0]-1); undo(); ok('되돌리기',n()==a)
ev('자료 정리').hover(); ev('자료 정리').locator('.cal-delete-button').click(); pg.wait_for_timeout(300); ok('할 일은 TODAY에서도 삭제',n()[:2]==[a[0]-1,a[1]-1],(a,n())); undo(); ok('할 일 되돌리기',n()==a,(a,n()))
ev('산책').hover(); ev('산책').locator('.cal-delete-button').click(); pg.wait_for_timeout(300); ok('반복은 그날만',ev('산책').count()==0 and n()[2]==1); pg.evaluate("renderAll()"); pg.wait_for_timeout(200); ok('지운 날이 다시 생기지 않음',ev('산책').count()==0); undo()
ev('글 한 편').hover(); ev('글 한 편').locator('.cal-return-arrow').click(); pg.wait_for_timeout(300); ok('TODAY로 되돌리기',ev('글 한 편').count()==0 and n()[1]==a[1]); undo()
ev('글 한 편').hover(); ev('글 한 편').locator('.cal-pomo-button').click(); pg.wait_for_timeout(600); ok('포모도로',pg.evaluate("!!pomoDeskOpen||!!pomoSession")); pg.evaluate("()=>{if(pomoDeskOpen&&typeof pomoCloseDesk==='function')pomoCloseDesk()}"); pg.wait_for_timeout(300)
pg.keyboard.press('w'); pg.wait_for_timeout(500); ev('치과').hover(); pg.wait_for_timeout(150); pg.screenshot(path=S+'ct-week.png')
finish()
