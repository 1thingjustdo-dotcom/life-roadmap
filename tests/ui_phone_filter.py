"""휴대폰: 완료 항목 표시(성공·실패 안 보기)가 일간·주간·월간·오늘 할 일에서 실제로 숨긴다. 메뉴는 누른 단추 옆에 어느 목록인지와 함께 열린다."""
from lib import *
pg.set_viewport_size({'width':390,'height':844}); pg.goto(O+'/'); pg.wait_for_timeout(1500)
pg.evaluate("""()=>{const t=M.today();for(const [i,n] of ['성공 항목','실패 항목','남은 항목'].entries()){
 checklistWriteRule(data,'d'+i,{title:'일간 '+n,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:i,archived:false});
 weeklyWriteRule(data,'w'+i,{title:'주간 '+n,source:'manual',unit:'count',target:1,order:i,archived:false});
 monthlyWriteRule(data,'m'+i,{title:'월간 '+n,source:'manual',unit:'count',target:1,order:i,archived:false});addUncategorizedToday(data,t,'할 일 '+n)}
 for(const [i,s] of ['success','failure'].entries()){checklistSetOutcome(data,'d'+i,t,s);weeklySetOutcome(data,'w'+i,t,s);monthlySetOutcome(data,'m'+i,t,s);const e=M.list(data,t).find(e=>M.task(data,e.taskId).title==='할 일 '+['성공 항목','실패 항목'][i]);M.setExecutionOutcome(data,e.id,s)}
 run(()=>{})}"""); pg.wait_for_timeout(600)
rows=lambda k:pg.evaluate("k=>[...document.querySelectorAll(k==='today'?'#today .today-task-row':'.daily-checklist[data-checklist-kind=\"'+k+'\"] .checklist-row')].filter(n=>n.getClientRects().length).map(n=>n.classList.contains('checklist-done')||n.classList.contains('today-completed-visible')&&/성공/.test(n.textContent)?'성공':n.classList.contains('checklist-failed')?'실패':'남음')",k)
segs=pg.evaluate("JSON.stringify(PHONE_SEGS.today)"); week=[x for x in json.loads(segs) if x[0]!='day'][0][0]
for k in ('daily','weekly','monthly'):
    pg.evaluate("k=>{phoneSeg.today=k;paintPhoneSeg();schedulePhoneFit()}",'day' if k=='daily' else week); pg.wait_for_timeout(400)
    if not rows(k): pg.evaluate("k=>{checklistFold[k]=false;renderAll()}",k); pg.wait_for_timeout(300)
    f=lambda v:(pg.evaluate("([k,v])=>setChecklistFilter(k,v)",[k,v]),pg.wait_for_timeout(200),rows(k))[2]
    ok(k+' 모두 보기',sorted(f('all'))==['남음','성공','실패'],rows(k)); ok(k+' 둘 다 안 보기',f('hide-both')==['남음'],rows(k)); ok(k+' 성공만 안 보기',sorted(f('hide-success'))==['남음','실패'],rows(k)); ok(k+' 실패만 안 보기',sorted(f('hide-failure'))==['남음','성공'],rows(k))
# by hand, the way a person does it
pg.evaluate("phoneSeg.today='day';paintPhoneSeg();setChecklistFilter('daily','all')"); pg.wait_for_timeout(400)
head=pg.locator('.daily-checklist[data-checklist-kind=daily] .phone-head-menu').first; at=head.bounding_box(); head.click(); pg.wait_for_timeout(200); pg.locator('#phone-sheet button',has_text='설정').first.click(); pg.wait_for_timeout(300)
m=pg.locator('#checklist-view-menu').bounding_box(); ok('메뉴가 누른 곳 옆에',abs(m['y']-(at['y']+at['height']))<12 and m['x']+m['width']>at['x'],[m,at]); ok('어느 목록인지 보임','일간 체크리스트' in pg.inner_text('#checklist-view-menu'))
pg.locator('#checklist-view-menu button',has_text='완료 항목 표시').click(); pg.wait_for_timeout(200); pg.screenshot(path=S+'pf0.png'); pg.locator('[role=menuitemradio]',has_text='모두 안 보기').click(); pg.wait_for_timeout(300); ok('골라서 숨기기',rows('daily')==['남음'],rows('daily')); pg.keyboard.press('Escape'); pg.reload(); pg.wait_for_timeout(1500); ok('새로고침해도 유지',rows('daily')==['남음'],rows('daily')); pg.screenshot(path=S+'pf1.png')
finish()
