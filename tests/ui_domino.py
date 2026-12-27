from lib import *
pg.goto(O+'/'); pg.wait_for_timeout(1500)
pg.evaluate("""()=>{const all=Object.keys(strategyData(data).dominos);['첫째 도미노 시험','둘째 도미노 시험','셋째 도미노 시험'].forEach((t,i)=>dominoNew(data,t,i?'':'한 곳 확정'));
  data.focusBottlenecks=[{id:'f1',title:'예전 병목 내용',reason:'',criterion:'',taskIds:[],startDate:'2026-12-20',createdAt:new Date().toISOString(),completedAt:null}];
  strategyWrite(data,'currentSituation',{text:'처음 상황',updatedOn:'2026-12-01'});run(()=>{});save()}""")
st('?token=TESTKEY'); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1500); pg.reload(); pg.wait_for_timeout(2500)
vis=lambda q: pg.evaluate("q=>[...document.querySelectorAll(q)].filter(e=>e.getClientRects().length).length",q)
ok('홈에서 병목 칸 사라짐',vis('#bottleneck-panel')==0); ok('홈에서 현재 상황 칸 사라짐',vis('#current-situation-panel')==0); ok('TODAY의 병목 줄 사라짐',vis('.today-focus')==0)
print('  도미노 제목:',pg.evaluate("(()=>{const e=document.querySelector('.domino-heading strong,.domino-heading [aria-label*=제목]');return e?(e.value||e.textContent):null})()"))
ok('첫 도미노에만 병목 표시',vis('.domino-bottleneck-tag')==1 and pg.evaluate("document.querySelector('.domino-bottleneck-tag').closest('.domino-card').querySelector('textarea').value")=='첫째 도미노 시험')
pg.screenshot(path=S+'h1.png')
g=wait(lambda:(st()['files'] and st())); t=[v for k,v in g['files'].items() if k.startswith(pg.evaluate('M.today()'))][0]
sec=t.split('## 지금 병목과 우선순위 기준')[1].split('##')[0]; print('  브리핑:',sec.strip()); ok('브리핑 병목 = 도미노 1순위','첫째 도미노 시험' in sec and '예전 병목' not in t)
pg.evaluate("openAIBrief()"); pg.wait_for_timeout(900); print('  표시:',pg.inner_text('.ai-brief-situation summary')); pg.click('.ai-brief-situation summary'); pg.wait_for_timeout(300); pg.screenshot(path=S+'h2.png')
pg.fill('.ai-brief-situation textarea','바꾼 상황 시험'); pg.click('.ai-brief-preview'); pg.wait_for_timeout(500)
ok('미리보기에 바로 반영','바꾼 상황 시험' in pg.input_value('.ai-brief-preview')); ok('수정일 갱신','수정 '+pg.evaluate('M.today()') in pg.inner_text('.ai-brief-situation summary'))
g=wait(lambda:(lambda s:s if any('바꾼 상황 시험' in v for v in s['files'].values()) else None)(st()),30); ok('저장 후 AI 팀에도 전송',bool(g))
pg.keyboard.press('Escape'); pg.wait_for_timeout(300); pg.evaluate("if($('dialog').open)$('dialog').close();dominoCompletedDialog()"); pg.wait_for_timeout(300); pg.click('text=이전 병목 기록'); pg.wait_for_timeout(300); ok('예전 병목 기록 보존','예전 병목 내용' in pg.inner_text('#dialog')); pg.evaluate("$('dialog').close()")
pg.evaluate("()=>{const x=dominoItems(data)[0];dominoComplete(data,x.id,true);run(()=>{});save()}"); pg.wait_for_timeout(400)
ok('완료하면 다음 도미노가 병목',pg.evaluate("document.querySelector('.domino-bottleneck-tag').closest('.domino-card').querySelector('textarea').value")=='둘째 도미노 시험')
pg.reload(); pg.wait_for_timeout(2000); ok('다시 열어도 기록 유지',pg.evaluate("currentSituation(data).text")=='바꾼 상황 시험' and pg.evaluate("data.focusBottlenecks.length")==1)
pg.evaluate("todayPriorityDialog(M.today())"); pg.wait_for_timeout(300); ok('우선순위 창에 예전 병목 없음','예전 병목 내용' not in pg.inner_text('#dialog')); pg.evaluate("$('dialog').close()")
pg.set_viewport_size({'width':390,'height':844}); pg.reload(); pg.wait_for_timeout(2500); pg.screenshot(path=S+'h3.png'); ok('휴대폰에서도 사라짐',vis('#bottleneck-panel')+vis('#current-situation-panel')+vis('.today-focus')==0)
finish()
