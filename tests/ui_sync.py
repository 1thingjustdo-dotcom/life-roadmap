from lib import *
pg.goto(O+'/'); pg.wait_for_timeout(1500)
pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1500)
s=st(); ok('첫 저장',s['rev']==1,s['rev']); ok('열쇠 등록 전에는 보내지 않음',s['files'] is None and not s['log'])
st('?token=TESTKEY'); pg.reload(); g=wait(lambda:(st()['files'] and st())); ok('열쇠 등록 뒤 처음 열 때 전송',bool(g))
today=pg.evaluate("M.today()"); nxt=pg.evaluate("M.shift(M.today(),1)"); ok('오늘과 내일 파일',g and set(g['files'])=={'README.md',today+'.md',nxt+'.md'},g and list(g['files']))
# edits: task today, situation text, DAILY RECORD, life memo
print('  메모 구조:',pg.evaluate("Object.keys(data).join(',')")[:300])
pg.evaluate("""()=>{const c=data.categories[0].id;M.assign(data,M.addTask(data,c,'자동전송 시험 할 일').id,M.today());M.setCellText?0:0;data.notes;save()}""")
t0=time.time(); g=wait(lambda:(lambda s:s if s['files'] and '자동전송 시험 할 일' in s['files'].get(today+'.md','') else None)(st()),30); dt=time.time()-t0
ok('수정 내용 자동 전송',bool(g)); print('  수정부터 전송까지 %.1f초'%dt)
ok('내일 파일에 미완료 이월',g and '자동전송 시험 할 일' in g['files'][nxt+'.md'].split('## TASK BANK')[0])
ok('화면 기록은 이월되지 않음',pg.evaluate("M.list(data,M.shift(M.today(),1)).length")==0)
pg.wait_for_timeout(11000); t0=time.time()
pg.evaluate("()=>{const c=data.categories[0].id;M.assign(data,M.addTask(data,c,'두번째 할 일').id,M.today());save()}")
g=wait(lambda:(lambda s:s if '두번째 할 일' in s['files'].get(today+'.md','') else None)(st()),30); print('  쉬었다가 수정한 경우 %.1f초'%(time.time()-t0)); ok('두번째 수정 전송',bool(g))
x=g['files'][today+'.md']; ok('현재 시각 문구 없음','현재 시각은' not in x); ok('사업별 프롬프트 요청 대신 업무 분배','사업별 채팅에 붙여넣을' not in x and 'RULES.md' in x); ok('삶의 방향 메모 제외','삶의 방향 특이사항' not in x)
n=len(st()['log']); pg.wait_for_timeout(13000); ok('수정이 없으면 보내지 않음',len(st()['log'])==n)
rev=st()['rev']; st('?mode=401'); pg.evaluate("()=>{M.assign(data,M.addTask(data,data.categories[0].id,'열쇠 만료 중 할 일').id,M.today());save()}")
wait(lambda:st()['sync']['error'],30); s=st(); ok('전송이 실패해도 로드맵은 저장됨',s['rev']>rev and s['sync']['error'],s['sync'])
pg.evaluate("openAIBrief()"); pg.wait_for_timeout(1200); pg.screenshot(path=S+'err.png'); print(pg.evaluate("(()=>{const i=document.querySelector('.ai-brief-sync input'),r=i.getBoundingClientRect(),c=getComputedStyle(i);return [r.width,r.height,c.display,c.visibility,c.opacity]})()")); print('  표시:',pg.inner_text('.ai-brief-sync'))
st('?mode=ok'); pg.click('.ai-brief-sync input'); pg.wait_for_timeout(800); print('  표시:',pg.inner_text('.ai-brief-sync')); ok('끄기 저장',st()['sync']['enabled']==0)
pg.click('.ai-brief-sync input'); g=wait(lambda:(lambda s:s if '열쇠 만료 중 할 일' in s['files'].get(today+'.md','') else None)(st()),30); ok('다시 켜면 밀린 내용 전송',bool(g)); pg.wait_for_timeout(600)
print('  표시:',pg.inner_text('.ai-brief-sync')); pg.screenshot(path=S+'ok.png')
ok('복사용 브리핑은 기존 그대로','사업별 채팅에 붙여넣을' in pg.input_value('.ai-brief-preview'))
pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(500); pg.screenshot(path=S+'m.png')
# the bank: its steps go along, in the order they are worked off, and something finished from it is marked
B="aiBriefBuild(data,{scope:'all',intent:'priority',includeNotes:false,includeLifeNotes:false,lifeDays:7})"
pg.evaluate("""()=>run(()=>{const c=data.categories[0].id;for(const t of data.tasks)if(M.bankState(data,t)==='waiting')M.removeBank(data,t.id);for(const [n,l] of [['그냥 생각',''],['언젠가 일','later'],['다음 일','next'],['지금 일','now']])bankLaneSet(data,M.addTask(data,c,n),l)})""")
box=lambda:[x for x in pg.evaluate(B).split('## TASK BANK')[1].split('##')[0].strip().split('\n')[1:] if x]
v=box(); ok('창고: 지금, 다음, 언젠가, 미지정 순서',[x[2:x.index(')')+1] for x in v[1:]]==['(지금)','(다음)','(언젠가)','(미지정)'],v); ok('창고: 단계마다 몇 개인지',v[0]=='- 모두 4개: 지금 1개, 다음 1개, 언젠가 1개, 미지정 1개',v[0])
pg.evaluate("()=>run(()=>{const t=data.tasks.find(t=>t.title==='지금 일'),e=M.assign(data,t.id,M.today());M.setExecutionOutcome(data,e.id,'success')})"); t=pg.evaluate(B); ok('창고에서 꺼내 끝낸 일 표시',re.search('성공 · .*지금 일 \\(창고에서 꺼낸 일\\)',t) and len(box())==4,t.split('평가한 할 일')[1][:200])
# notes: only those of the owner's work, in a file of their own, and a later edit follows by itself
pg.evaluate("""()=>{const t=M.today(),c=categoryAll(data);run(()=>{const g=c.find(g=>/본업|수익/.test(g.title))||c[0];g.title='본업 · 수익화';const h=c.find(x=>x!==g);h.title='건강';
 checklistWriteRule(data,'mw',{title:'핵심 한가지',categoryId:g.id,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:90,archived:false});checklistWriteRule(data,'mh',{title:'운동',categoryId:h.id,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:91,archived:false});
 M.setDetail(data,M.cellNoteKey('checklist:mw'),[{id:'a1',type:'heading',text:'첫 묶음',checked:false,bold:false},{id:'a2',type:'text',text:'영상 공통 질문',checked:false,bold:false}]);M.setDetail(data,M.cellNoteKey('checklist:mh'),[{id:'b1',type:'text',text:'병원 이야기',checked:false,bold:false}])})}""")
g=wait(lambda:(lambda s:s if '영상 공통 질문' in s['files'].get('memo.md','') else None)(st()),40); m=g and g['files']['memo.md'] or ''
ok('본업 메모만 따로 전송','### 첫 묶음' in m and '핵심 한가지 (일간 체크리스트)' in m and '병원' not in json.dumps(g['files'],ensure_ascii=False),m); ok('하루 파일에는 메모가 없음',g and '영상 공통 질문' not in g['files'][today+'.md'])
pg.evaluate("run(()=>M.setDetail(data,M.cellNoteKey('checklist:mw'),[{id:'a2',type:'text',text:'고친 메모',checked:false,bold:false}]))"); ok('메모를 고치면 저절로 다시 전송',bool(wait(lambda:(lambda s:s if '고친 메모' in s['files'].get('memo.md','') else None)(st()),40)))
finish()
