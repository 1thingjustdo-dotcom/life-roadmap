"""Steps of a TODAY item: opened below the row, kept until done, written by hand or handed over by an AI, and worked through beside the timer."""
from lib import *
from lib import _route
pg.goto(O+'/'); pg.wait_for_timeout(1500)
SEED="""()=>{data.settings.focusMode=true;data.settings.calHidden=false;data.settings.calView='day';const t=M.today(),all=[0,1,2,3,4,5,6];run(()=>{
 for(const n of ['자료 정리','전화하기'])addUncategorizedToday(data,t,n);
 for(const [i,n] of ['수익화 핵심 오늘의 한가지','영어 실전 연습','언어 통합 연습실','독서','운동'].entries())checklistWriteRule(data,'d'+i,{title:n,source:'manual',unit:'check',target:1,days:all,order:i,archived:false,...(i?{}:{category:'본업 · 수익화'})});
 scheduleChecklistCalendar(data,'d0',t,780,900);weeklyWriteRule(data,'w0',{title:'주간 일',source:'manual',unit:'count',target:1,order:0,archived:false})});checklistFold.daily=checklistFold.weekly=false;renderAll()}"""
pg.evaluate(SEED); pg.keyboard.press('3'); pg.wait_for_timeout(700)
R=lambda i:pg.locator('#today-panel .checklist-row[data-checklist-id=%s],#today-panel .checklist-row[data-weekly-id=%s]'%(i,i)).first
T=lambda n:pg.locator('#today-panel .today-task-row',has_text=n); BX=pg.locator('#today-panel .step-box'); P=lambda k='checklist:d0':pg.evaluate("k=>stepPlan(data,k)",k); texts=lambda root=BX:[x.input_value() for x in root.locator('.step-row .step-text').all()]
H=lambda:pg.evaluate("Object.fromEntries([...document.querySelectorAll('#today-panel .checklist-row')].filter(n=>n.offsetWidth).map(n=>[n.dataset.checklistId||n.dataset.weeklyId||n.dataset.exec,Math.round(n.getBoundingClientRect().height)]))")
def open_(r): r.locator('.checklist-title,.weekly-action-field,.tasktext').first.hover(); r.locator('.step-open,.step-chip').click(); pg.wait_for_timeout(500)
h0=H(); ok('단계가 없으면 숫자 표시 없음',pg.locator('.step-chip').count()==0); pg.mouse.move(5,5); pg.wait_for_timeout(150); ok('단추는 마우스를 올려야',R('d0').locator('.step-open').evaluate("n=>getComputedStyle(n).opacity")=='0')
open_(R('d0')); ok('줄 바로 아래에 펼쳐짐',BX.count()==1 and BX.evaluate("n=>n.previousElementSibling.dataset.checklistId")=='d0'); ok('바로 적을 수 있음',pg.evaluate("document.activeElement.className").startswith('step-new'))
pg.keyboard.type('형식 고르기'); pg.keyboard.press('Enter'); pg.wait_for_timeout(350); pg.keyboard.type('대본 쓰기'); pg.keyboard.press('Enter'); pg.wait_for_timeout(350); ok('Enter로 이어서 추가',texts()==['형식 고르기','대본 쓰기'],texts())
t=BX.locator('.step-title'); t.fill('한국어 숏폼 1편'); t.press('Enter'); pg.wait_for_timeout(700); ok('작업 이름',P()['title']=='한국어 숏폼 1편' and t.input_value()=='한국어 숏폼 1편')
PLAN='''### 한국어 숏폼 첫 1편 올리기

✓ 1. 경쟁 콘텐츠 분석
**▶ 2. 형식 고르기 · 대표님**
3. 주제, 메시지, 제목 정하기 · AI → 대표님 확인
4. 대본 쓰기 · AI
5. 그림 만들기 · AI
6. 목소리 만들기 · AI
7. 편집하기 · AI
8. 첫 화면 만들기 · AI
9. 채널 만들기 · 대표님
10. 채널 설정 · 대표님
11. 마지막 검수 · GPT
12. 업로드 · 대표님

다음: 형식을 골라 주세요.

규칙 20번'''
paste=lambda text:pg.evaluate("t=>{const n=document.querySelector('#today-panel .step-new');n.focus();const d=new DataTransfer();d.setData('text/plain',t);n.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}",text)
paste(PLAN); pg.wait_for_timeout(900); p=P(); ok('AI의 단계표 붙여넣기',p['title']=='한국어 숏폼 첫 1편 올리기' and len(p['steps'])==12 and [s['done'] for s in p['steps']][:3]==[True,False,False] and [s['who'] for s in p['steps']][1:4]==['대표님','AI → 확인','AI'],p)
ok('남은 단계를 8개까지 보임',len(texts())==8 and texts()[0]=='형식 고르기',texts()); ok('나머지는 더 보기',BX.locator('.step-more',has_text='뒤에 남은 3개 더 보기').count()==1); ok('지금 단계 하나만 강조',BX.locator('.step-row.is-now').count()==1 and BX.locator('.step-row.is-now .step-text').input_value()=='형식 고르기')
pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(700); h1=H(); ok('다른 항목의 높이는 그대로',h1==h0,[h0,h1]); ok('넘치면 TODAY 안에서 스크롤',pg.evaluate("(()=>{const p=$('today-panel');return p.scrollHeight>p.clientHeight+1&&getComputedStyle(p).overflowY!=='hidden'})()")); pg.screenshot(path=S+'st_open.png')
BX.locator('.step-more',has_text='더 보기').click(); pg.wait_for_timeout(400); ok('모두 보기',len(texts())==11); BX.locator('.step-more',has_text='끝난 단계 1개').click(); pg.wait_for_timeout(400); ok('끝난 단계도',len(texts())==12 and texts()[0]=='경쟁 콘텐츠 분석')
chip=R('d0').locator('.step-chip'); ok('줄에는 1/12',chip.inner_text()=='1/12'); BX.locator('.step-row.is-now .step-check').click(); pg.wait_for_timeout(400); ok('끝내면 다음 단계로',chip.inner_text()=='2/12' and BX.locator('.step-row.is-now .step-text').input_value()=='주제, 메시지, 제목 정하기')
pg.keyboard.press('Control+z'); pg.wait_for_timeout(400); ok('되돌리기',chip.inner_text()=='1/12'); BX.locator('.step-row.is-now .step-check').click(); pg.wait_for_timeout(400)
x=BX.locator('.step-row.is-now .step-text'); x.fill('주제와 제목 정하기'); x.press('Enter'); pg.wait_for_timeout(700); ok('직접 고치기',P()['steps'][2]['text']=='주제와 제목 정하기'); BX.locator('.step-row.is-now .step-who').select_option('대표님'); pg.wait_for_timeout(300); ok('누가 할지 바꾸기',P()['steps'][2]['who']=='대표님')
r5=BX.locator('.step-row',has=pg.locator('[aria-label="5단계"]')); r5.hover(); r5.locator('.step-delete').click(); pg.wait_for_timeout(400); ok('단계 삭제',len(P()['steps'])==11 and '그림 만들기' not in [s['text'] for s in P()['steps']]); pg.click('#toast button'); pg.wait_for_timeout(400); ok('삭제 되돌리기',len(P()['steps'])==12)
a=BX.locator('.step-row',has=pg.locator('[aria-label="6단계"]')); c=BX.locator('.step-row',has=pg.locator('[aria-label="4단계"]')); a.locator('.step-grip').drag_to(c,target_position={'x':200,'y':3}); pg.wait_for_timeout(400); ok('드래그로 순서 바꾸기',[s['text'] for s in P()['steps']][3:6]==['목소리 만들기','대본 쓰기','그림 만들기'],[s['text'] for s in P()['steps']])
paste(PLAN.replace('12. 업로드 · 대표님','12. 업로드 · 대표님\n13. 반응 보기 · AI')); pg.wait_for_timeout(700); ok('새 표로 바꿔도 끝낸 표시는 남음',len(P()['steps'])==13 and P()['steps'][1]['done'] is True,P()['steps'][:3])
paste('하나 더\n둘 더'); pg.wait_for_timeout(600); ok('번호 없는 여러 줄은 뒤에 추가',[s['text'] for s in P()['steps']][-2:]==['하나 더','둘 더'] and len(P()['steps'])==15)
ok('표 모양도 읽음',pg.evaluate("t=>stepParse(t)",'| 단계 | 누가 |\n|---|---|\n| **1. 형식 고르기 (지금)** | **대표님** |\n| 2. 대본 완성 | AI |')['steps']==[{'text':'형식 고르기','who':'대표님','done':False},{'text':'대본 완성','who':'AI','done':False}])
# one at a time; every kind of item
open_(R('d2')); ok('하나만 펼쳐짐',BX.count()==1 and BX.get_attribute('data-step-key')=='checklist:d2'); pg.keyboard.type('연습 화면 그리기'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(600)
open_(R('w0')); ok('주간도',BX.get_attribute('data-step-key').startswith('checklist:')and BX.evaluate("n=>n.previousElementSibling.dataset.weeklyId")=='w0'); open_(T('자료 정리')); ok('오늘 할 일도',BX.get_attribute('data-step-key').startswith('task:')); pg.keyboard.type('폴더 만들기'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400); ok('할 일에 단계',T('자료 정리').locator('.step-chip').inner_text()=='0/1')
pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(600); BX.locator('.step-close').click(); pg.wait_for_timeout(400); ok('접기',BX.count()==0 and H()==h0,[H(),h0])
pg.evaluate("setDate(M.shift(M.today(),1))"); pg.wait_for_timeout(400); ok('다음 날에도 이어짐',pg.locator('#today-panel [data-checklist-id=d0] .step-chip').inner_text()=='2/15'); pg.evaluate("setDate(M.today())"); pg.wait_for_timeout(300)
# beside the timer
R('d0').locator('.checklist-title').hover(); R('d0').locator('.today-pomo').click(); pg.wait_for_timeout(600); F=pg.locator('#pomodoro .step-box'); ok('타이머 아래에 단계가 모두',F.count()==1 and len(texts(F))==13,len(texts(F))); ok('타이머에 지금 단계 이름',pg.inner_text('.pomo-mini-name').startswith('주제')); ok('캘린더도 함께',pg.locator('#calendar').is_visible())
ok('나머지는 접혀 있음',not pg.evaluate("document.querySelector('.pomo-more').open") and not pg.locator('#pomodoro .production-clock-column').is_visible()); pg.screenshot(path=S+'st_focus.png'); pg.click('.pomo-primary'); pg.wait_for_timeout(300); ok('시작',pg.evaluate("pomoSession.status")=='running')
was=pg.inner_text('.pomo-mini-name'); F.locator('.step-row.is-now .step-check').click(); pg.wait_for_timeout(500); ok('끝내면 타이머 이름도 바뀌고 시간은 계속',pg.inner_text('.pomo-mini-name')!=was and pg.evaluate("pomoSession.status")=='running'); pg.locator('#pomodoro .step-new').fill('타이머에서 추가'); pg.locator('#pomodoro .step-new').press('Enter'); pg.wait_for_timeout(400); ok('타이머 화면에서 추가',P()['steps'][-1]['text']=='타이머에서 추가')
pg.click('.pomo-more>summary'); pg.wait_for_timeout(300); ok('펼치면 제작 타이머와 메모',pg.locator('#pomodoro .production-clock-column').is_visible() and pg.locator('#pomodoro .pomo-memo').is_visible()); pg.screenshot(path=S+'st_more.png'); pg.click('.pomo-more>summary'); pg.wait_for_timeout(200)
for w,hh in ((1400,900),(1900,1000)):
    pg.set_viewport_size({'width':w,'height':hh}); pg.wait_for_timeout(500); ok('%d: 옆으로 넘치지 않음'%w,pg.evaluate("(()=>{const p=$('pomodoro');return p.scrollWidth<=p.clientWidth+1})()"))
pg.evaluate("()=>run(()=>{data.settings.theme='dark'})"); pg.wait_for_timeout(300); pg.screenshot(path=S+'st_dark.png'); pg.evaluate("()=>run(()=>{data.settings.theme='light'})"); pg.evaluate("pomoMinimize()"); pg.wait_for_timeout(300)
# an AI hands a plan over
pg.evaluate("fetch('/__set?token=TESTKEY')"); pg.wait_for_timeout(200); ok('받을 것이 없으면 빈 목록',pg.evaluate("fetch('/api/steps').then(r=>r.json())")=={'plans':[]})
pl=[{'id':'x1','at':'2027-01-03 01:00','for':'언어 통합','title':'연습실 만들기','steps':[{'t':'연습 화면 그리기','who':'AI','done':True},{'t':'시험하기','who':'대표님'}]}]
pg.evaluate("p=>fetch('/__set?steps='+encodeURIComponent(JSON.stringify({plans:p})))",pl); pg.wait_for_timeout(200); ok('업무 저장소의 단계표를 읽음',pg.evaluate("fetch('/api/steps').then(r=>r.json())")=={'plans':pl}); ok('읽기만 됨',pg.evaluate("fetch('/api/steps',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}).then(r=>r.status)")==405)
ok('AI가 보낸 단계표',pg.evaluate("p=>stepApply(p)",pl)==1 and [s['done'] for s in P('checklist:d2')['steps']]==[True,False] and P('checklist:d2')['title']=='연습실 만들기',P('checklist:d2')); ok('한 번만 받음',pg.evaluate("p=>stepApply(p)",pl)==0); ok('없는 항목은 넘어감',pg.evaluate("p=>stepApply(p)",[{**pl[0],'id':'x2','for':'없는 항목'}])==0)
m=pg.evaluate("briefingMemo(data,M.today())"); ok('뮤즈가 읽는 메모에 본업 단계만','### 단계표 · 한국어 숏폼 첫 1편 올리기 (3/16)' in m and '▶ 4. ' in m and '연습실 만들기' not in m,m[:400])
# phone
c2=b.new_context(viewport={'width':360,'height':740},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p2=c2.new_page(); p2.on('pageerror',lambda e:errs.append(str(e))); p2.goto(O+'/'); p2.wait_for_timeout(1500)
p2.evaluate(SEED); p2.evaluate("t=>{stepOpenKey='checklist:d0';stepPaste('checklist:d0',t);phoneSeg.today='day';setPhoneTab('today');renderAll()}",PLAN); p2.wait_for_timeout(700); p2.screenshot(path=S+'st_phone.png'); q=p2.evaluate("(()=>{const n=document.querySelector('#upper .step-box'),r=n.getBoundingClientRect();return [r.left>=0,r.right<=innerWidth+1,n.scrollWidth<=n.clientWidth+1,document.querySelector('.step-check').getBoundingClientRect().height]})()"); ok('휴대폰: 화면 안, 단추는 누르기 쉬움',q[:3]==[True,True,True] and q[3]>=26,q)
p2.evaluate("stepToggle('checklist:d0')"); p2.wait_for_timeout(300); p2.locator('[data-checklist-id=d1] .phone-more').evaluate("n=>n.click()"); p2.wait_for_timeout(300); p2.locator('#phone-sheet button',has_text='단계 나누기').first.click(); p2.wait_for_timeout(500); ok('휴대폰: 메뉴에서 단계 나누기',p2.evaluate("document.querySelector('#upper .step-box')?.dataset.stepKey")=='checklist:d1')
finish()
