"""긴 메모의 가운데를 고쳐도 화면과 커서가 그 자리에 있음."""
from lib import *
pg.set_viewport_size({'width':1428,'height':1000}); pg.goto(O+'/'); pg.wait_for_timeout(1200)
pg.evaluate("()=>{const t=Array.from({length:90},(_,i)=>'줄 '+(i+1)).join('\\n');run(()=>{const v=M.calSet(data,{date:M.today(),start:600,end:660,title:'긴 메모'});M.setDetail(data,M.calendarNoteKey(data,v),[{id:'x',type:'text',text:t}])});openCalendarItem(data.calendarEvents.at(-1).id)}"); pg.wait_for_timeout(600)
where="()=>{const f=document.querySelector('#detail-drawer textarea.detail-main'),out=[];for(let n=f;n&&n!==document.documentElement;n=n.parentElement)if(n.scrollTop)out.push([n.id||n.className,Math.round(n.scrollTop)]);return [out,document.activeElement===f,f.selectionStart,f.value.split('\\n').length,f.clientHeight,f.scrollHeight]}"
top=lambda:pg.evaluate("document.querySelector('#detail-drawer .detail-body').scrollTop")
def put(line): pg.evaluate("n=>{const f=document.querySelector('#detail-drawer textarea.detail-main');f.focus({preventScroll:true});const at=f.value.split('\\n').slice(0,n).join('\\n').length;f.setSelectionRange(at,at);document.querySelector('#detail-drawer .detail-body').scrollTop=n*18}",line); pg.wait_for_timeout(200)
for line in (45,70,20):
    put(line); was=top(); moved=[]
    for k in ('가','Enter','나','Enter','Backspace','다'):
        pg.keyboard.press(k) if len(k)>1 else pg.keyboard.insert_text(k); pg.wait_for_timeout(100); moved.append(abs(top()-was))
    ok(f'{line}번째 줄에 써도 화면이 안 움직임',max(moved)<=20,moved)
put(45); was=pg.evaluate(where); pg.evaluate("renderAll()"); pg.wait_for_timeout(400); now=pg.evaluate(where); ok('쓰는 중에 화면을 다시 그려도 커서와 위치 그대로',now[1] and now[2]==was[2] and abs(now[0][0][1]-was[0][0][1])<=2,(was,now))
pg.keyboard.insert_text('이어서'); pg.wait_for_timeout(200); ok('그 자리에 이어 씀',pg.evaluate("()=>{const f=document.querySelector('#detail-drawer textarea.detail-main');return f.value.slice(0,f.selectionStart).endsWith('이어서')&&f.selectionStart<f.value.length-100}"))
pg.keyboard.press('Control+End'); [pg.keyboard.press('Enter') for _ in range(3)]; pg.wait_for_timeout(300); ok('맨 끝에 쓰면 따라 내려감',pg.evaluate("()=>{const q=document.querySelector('#detail-drawer .detail-body');return q.scrollTop>600}"))
# one memo alone can be folded as well, and stays so when it is opened again
pg.evaluate("document.querySelector('#detail-drawer .detail-body').scrollTop=0"); f=pg.locator('#detail-drawer .memo-section-fold'); ok('메모가 1개여도 접기 단추',f.count()==1); pg.screenshot(path=S+'mf-open.png'); f.click(); pg.wait_for_timeout(200)
ok('접으면 첫 줄만',pg.locator('#detail-drawer textarea.detail-main').count()==0 and '줄 1' in pg.locator('#detail-drawer .memo-section-preview').inner_text()); pg.screenshot(path=S+'mf-closed.png')
pg.locator('#detail-drawer .memo-section-title').fill('이름 붙임'); pg.wait_for_timeout(200); pg.evaluate("()=>{const id=data.calendarEvents.at(-1).id;closeDetail();openCalendarItem(id)}"); pg.wait_for_timeout(400); ok('이름을 붙이고 다시 열어도 접힌 그대로',pg.locator('#detail-drawer .memo-section.is-closed').count()==1)
f.click(); pg.wait_for_timeout(200); ok('펼치면 내용 그대로',pg.evaluate("document.querySelector('#detail-drawer textarea.detail-main').value.split('\\n').length")>90)
pg.evaluate("closeDetail()"); pg.evaluate("calDialog({start:900,end:930})"); pg.wait_for_timeout(300); ok('새 일정의 메모는 늘 펼쳐짐',pg.locator('#dialog .memo-section-fold').count()==0 and pg.locator('#dialog .memo-section textarea').count()>0)
finish()
