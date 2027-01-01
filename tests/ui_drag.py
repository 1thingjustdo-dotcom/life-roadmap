"""색 막대와 끄는 손잡이가 겹치지 않고, 손잡이로 순서가 바뀜 (일간, 주간, 월간, 오늘 할 일)."""
from lib import *
pg.set_viewport_size({'width':1428,'height':1000}); pg.goto(O+'/'); pg.wait_for_timeout(1200)
pg.evaluate("""()=>{const d=M.today();run(()=>{for(const i of [1,2,3]){checklistWriteRule(data,'d'+i,{title:'일간 '+i,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:i,archived:false});weeklyWriteRule(data,'w'+i,{title:'주간 '+i,source:'manual',unit:'count',target:1,order:i,archived:false});monthlyWriteRule(data,'m'+i,{title:'월간 '+i,source:'manual',unit:'count',target:1,order:i,archived:false});addUncategorizedToday(data,d,'할 일 '+i)}data.settings.todaySort='manual'});checklistFold.weekly=checklistFold.monthly=false;renderAll()}""")
K={'일간':('data-checklist-id',"()=>checklistRules(data,M.today()).map(x=>x.title)"),'주간':('data-weekly-id',"()=>weeklyRules(data,M.today()).map(x=>x.title)"),'월간':('data-monthly-id',"()=>monthlyRules(data,M.today()).map(x=>x.title)"),'할 일':('data-exec',"()=>M.todayList(data,M.today()).map(e=>M.task(data,e.taskId).title)")}
for v in ('3','1'):
    pg.keyboard.press(v); pg.wait_for_timeout(700)
    for name,(attr,order) in K.items():
        rows=pg.locator(f'#upper .checklist-row[{attr}]'); r=rows.nth(2); r.hover(); pg.wait_for_timeout(150)
        gap=r.evaluate("n=>n.querySelector('.checklist-grip').getBoundingClientRect().left-n.querySelector('.weekly-category-field').getBoundingClientRect().right"); ok(f'{v} {name}: 막대와 손잡이가 떨어져 있음',gap>=0,gap)
        was=pg.evaluate(order); g=r.locator('.checklist-grip').bounding_box(); t=rows.nth(0).bounding_box(); pg.mouse.move(g['x']+3,g['y']+g['height']/2); pg.mouse.down(); pg.mouse.move(t['x']+60,t['y']+t['height']+6,steps=8); pg.mouse.move(t['x']+60,t['y']+4,steps=8); pg.wait_for_timeout(100); pg.mouse.up(); pg.wait_for_timeout(500)
        now=pg.evaluate(order); ok(f'{v} {name}: 끌어서 맨 위로',now==[was[2],was[0],was[1]],(was,now))
        rows=pg.locator(f'#upper .checklist-row[{attr}]'); bx=rows.nth(1).bounding_box(); pg.mouse.move(bx['x']+5,bx['y']+bx['height']/2); pg.wait_for_timeout(100); ok(f'{v} {name}: 막대는 분류',pg.evaluate("([x,y])=>document.elementFromPoint(x,y)?.matches('select.weekly-category-field')",[bx['x']+5,bx['y']+bx['height']/2])); pg.mouse.move(700,20)
finish()
