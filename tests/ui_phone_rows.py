"""휴대폰 체크리스트: 이름은 잘리지 않고, 상세 업무는 이름 바로 아래, 시간과 메모는 오른쪽 끝 한 줄. 요일과 상세 업무는 줄을 눌러 메뉴에서 정한다."""
from lib import *
from lib import _route
LONG='언어 통합 연습실을 만들어 하루에 한 번씩 말하고 듣는 연습을 끝까지 해 보기'
c2=b.new_context(viewport={'width':360,'height':740},has_touch=True,is_mobile=True,timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',_route); p=c2.new_page(); p.on('pageerror',lambda e:errs.append(str(e))); p.goto(O+'/'); p.wait_for_timeout(1500)
p.evaluate("""LONG=>{const t=M.today();run(()=>{
 for(const [i,[n,d]] of [['핵심 작업',''],[LONG,'대본을 가져와서 듣기 연습'],['정리','분배하기 '.repeat(40)]].entries()){checklistWriteRule(data,'d'+i,{title:n,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:i,archived:false});if(d)checklistSetDetail(data,t,'d'+i,d)}
 for(const [i,[n,d]] of [['인생 게임 콘텐츠 만들기','첫 편 쓰기'],['피아노, 작곡, 반주, 편곡 연습',''],['부동산 공부와 발품 기록 정리하기','']].entries()){weeklyWriteRule(data,'w'+i,{title:n,source:'manual',unit:'count',target:1,order:i,archived:false});if(d)checklistSetDetail(data,t,'w'+i,d,'weekly')}
 weeklySetWeekdays(data,'w1',t,[1,3,5]);addUncategorizedToday(data,t,LONG);
 data.calendarEvents.push({id:'e1',title:'a',date:t,start:780,end:900,checklistId:'d0'},{id:'e2',title:'b',date:t,start:930,end:990,checklistId:'d1'})});checklistFold.daily=checklistFold.weekly=false;phoneSeg.today='day';setPhoneTab('today');renderAll()}""",LONG); p.wait_for_timeout(500)
p.evaluate("document.querySelector('[data-checklist-id=d1] .note-btn').classList.add('has-note')"); p.evaluate("fitPhone()"); p.wait_for_timeout(200)
LOOK="""()=>[...document.querySelectorAll('#today-panel .checklist-row')].filter(r=>r.offsetWidth).map(r=>{const q=s=>[...r.querySelectorAll(s)].find(n=>n.getClientRects().length),n=q('.weekly-action-field,.checklist-title,.tasktext'),d=q('.checklist-detail'),w=q('.today-scheduled-badge,.today-time'),box=r.getBoundingClientRect(),a=n.getBoundingClientRect(),left=e=>e.getBoundingClientRect().left+parseFloat(getComputedStyle(e).paddingLeft)*(e.getBoundingClientRect().width/e.offsetWidth);
 return {name:(n.value||n.textContent).trim(),whole:n.scrollHeight<=n.clientHeight+2&&n.scrollWidth<=n.clientWidth+2,wide:a.width/box.width,under:!d||d.getBoundingClientRect().top>=a.bottom-6&&Math.abs(left(d)-left(n))<2,cut:!!d&&d.classList.contains('is-cut'),time:w?w.textContent.trim():'',right:w?Math.round(w.getBoundingClientRect().right):0,inside:r.scrollWidth<=r.clientWidth+1}})"""
v=p.evaluate(LOOK); p.screenshot(path=S+'pr_day.png')
ok('오늘: 이름이 모두 보임',len(v)==4 and all(x['whole'] and x['inside'] for x in v),v); ok('오늘: 이름 칸이 줄의 절반 넘게',all(x['wide']>.5 for x in v),v); ok('오늘: 상세 업무는 이름 아래, 같은 시작선',all(x['under'] for x in v),v)
ok('시간만 짧게',[x['time'] for x in v][:2]==['13:00','15:30'],v); ok('시간의 오른쪽 끝이 같음',len({x['right'] for x in v if x['right']})==1,v); ok('긴 상세 업무는 끝이 흐려짐',[x['cut'] for x in v if x['name']=='정리']==[True],v)
ok('오른쪽에는 시간과 메모만',p.evaluate("[...document.querySelectorAll('#today-panel .checklist-row-actions>*')].filter(n=>n.offsetWidth).every(n=>n.matches('.note-btn.has-note,.today-scheduled-badge,.today-time'))"))
p.evaluate("k=>{phoneSeg.today=k;paintPhoneSeg();fitPhone()}",p.evaluate("PHONE_SEGS.today[1][0]")); p.wait_for_timeout(300); v=p.evaluate(LOOK); p.screenshot(path=S+'pr_week.png')
ok('주간: 이름이 모두 보임',len(v)==3 and all(x['whole'] and x['inside'] and x['under'] for x in v),v); ok('주간: 요일 단추는 숨고 고른 요일만',p.evaluate("[...document.querySelectorAll('.week-day-pick')].every(n=>!n.offsetWidth)&&[...document.querySelectorAll('.week-day')].filter(n=>n.offsetWidth).length===3"))
row=lambda i:p.locator('[data-weekly-id=%s]'%i); menu=lambda t:p.locator('#phone-sheet button',has_text=t).first
row('w2').locator('.weekly-action-field').tap(); p.wait_for_timeout(200); menu('요일 정하기').tap(); p.wait_for_timeout(300); m=p.locator('.weekday-menu').bounding_box(); ok('요일 창이 화면 안에',m and m['x']>=0 and m['x']+m['width']<=360 and m['y']>40 and m['y']+m['height']<=740,m)
p.locator('.weekday-menu [data-day="2"]').tap(); p.wait_for_timeout(300); p.locator('.weekday-menu button',has_text='닫기').tap(); ok('요일이 정해짐',p.evaluate("weeklyRules(data,M.today()).find(x=>x.id==='w2').weekdays")==[2])
row('w1').locator('.weekly-action-field').tap(); p.wait_for_timeout(200); ok('정한 뒤에는 바꾸기',menu('요일 바꾸기').count()==1); menu('상세 업무 적기').tap(); p.wait_for_timeout(200); f=row('w1').locator('.checklist-detail'); ok('적는 칸이 열림',f.bounding_box()['width']>270,f.bounding_box()); p.keyboard.type('반주부터'); p.screenshot(path=S+'pr_edit.png'); p.keyboard.press('Enter'); p.wait_for_timeout(300)
ok('상세 업무 저장',p.evaluate("checklistDetail(data,M.today(),'w1','weekly')")=='반주부터'); ok('적은 글이 이름 아래에',all(x['under'] and x['whole'] for x in p.evaluate(LOOK)))
row('w0').locator('.weekly-action-field').tap(); p.wait_for_timeout(200); menu('내용 고치기').tap(); p.keyboard.type(' 더'); p.keyboard.press('Enter'); p.wait_for_timeout(300); ok('이름 고치기',p.evaluate("weeklyRules(data,M.today()).find(x=>x.id==='w0').title").endswith(' 더'))
c2.close(); finish()
