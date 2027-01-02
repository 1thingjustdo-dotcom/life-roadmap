"""표시 줄 수: 화면이 좁아 목록을 압축해도 이름은 정한 줄 수까지 보인다. 1줄로 정했을 때만 한 줄로 자른다."""
from lib import *
pg.set_viewport_size({'width':1500,'height':1000}); pg.goto(O+'/'); pg.wait_for_timeout(1500)
pg.evaluate("""()=>{const t=M.today();run(()=>{['핵심 작업\\n오늘의 한가지','운동','언어 통합 연습실 만들고 매일 연습하기','독서','점수','정리','아주 길어서 두 줄에도 다 들어가지 않는 이름을 가진 할 일을 적어 두고 어떻게 보이는지 확인하기'].forEach((n,i)=>checklistWriteRule(data,'d'+i,{title:n,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:i,archived:false}));
 ['첫째 주간 할 일\\n둘째 줄','둘째','셋째','넷째','다섯째','여섯째'].forEach((n,i)=>weeklyWriteRule(data,'w'+i,{title:n,source:'manual',unit:'count',target:1,order:i,archived:false}));for(const x of ['가','나','다','라'])addUncategorizedToday(data,t,x)});
 setChecklistLines('daily',2);setChecklistLines('weekly',2);checklistFold.daily=checklistFold.weekly=false;dividerAt=.38;strategyViewSave();renderAll()}"""); pg.wait_for_timeout(900)
LOOK="""()=>{const o={pack:+$('today-panel').dataset.pack};for(const r of document.querySelectorAll('#today-panel .checklist-row')){if(!r.offsetWidth)continue;const n=r.querySelector('.weekly-action-field,.checklist-title');if(n)o[r.dataset.checklistId||r.dataset.weeklyId]={h:n.clientHeight,all:n.scrollHeight<=n.clientHeight+2,cut:n.classList.contains('is-cut'),inside:n.getBoundingClientRect().bottom<=r.getBoundingClientRect().bottom+1}}return o}"""
packs=set()
LINE="()=>[...document.querySelectorAll('#today-panel .checklist-row>.checklist-detail.is-empty')].filter(n=>n.offsetWidth).every(n=>n.parentNode.clientHeight-n.offsetHeight<=6)"
for h in (1000,860,760):
    pg.set_viewport_size({'width':1500,'height':h}); pg.wait_for_timeout(700); v=pg.evaluate(LOOK); packs.add(v['pack'])
    ok('%d: 두 줄 이름이 두 줄로 보임'%h,all(v[i]['h']==30 and v[i]['all'] and not v[i]['cut'] for i in ('d0','d2','w0')),v)
    ok('%d: 한 줄 이름은 한 줄, 모두 칸 안에'%h,v['d1']['h']==15 and all(x['inside'] for k,x in v.items() if k!='pack'),v)
    ok('%d: 두 줄보다 길면 두 줄까지만, 끝이 흐림'%h,v['d6']['h']==30 and v['d6']['cut'],v['d6'])
    ok('%d: 가운데 선이 줄 높이만큼'%h,pg.evaluate(LINE))
    pg.locator('#today-panel').screenshot(path=S+'lines_%d.png'%h)
ok('압축된 상태에서 확인함',max(packs)>=2,packs)
pg.evaluate("setChecklistLines('daily',1)"); pg.wait_for_timeout(700); v=pg.evaluate(LOOK); ok('1줄로 정하면 한 줄',all(v[i]['h']==15 for i in ('d0','d2','d6')),v); ok('주간은 그대로 두 줄',v['w0']['h']==30,v['w0'])
finish()
