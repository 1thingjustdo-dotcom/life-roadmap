"""Opening an editor in place must not change the size of the cell, hide lines behind a scroll bar, or move the text."""
import lib
from lib import *
LONG='\\n'.join('%d. 이루고 싶은 모습을 적은 줄'%i for i in range(1,13))
SEED="""()=>{const t='%s';data.roadmap.vision=t;strategyWrite(data,'idealText',{a:t,b:t});strategyWrite(data,'lifeVision',t);for(const g of data.roadmap.goals){g.text='첫째 줄 목표\\n둘째 줄은 조금 더 길게 적어서 두 줄이 되게 합니다\\n셋째 줄\\n넷째 줄';g.criteria='매주 한 번 확인하는 기준을 길게 적은 줄'}
 yearAdd(data,yearMonths()[0],lifeScoreGoals(data)[0].id,'열두 달 목표를 두 줄이 되도록 아주 길게 적어서 고칠 때 크기를 확인합니다. 조금 더 길게 적습니다. 넓은 화면에서도 두 줄이 되게 합니다.');bucketAdd(data,'하고 싶은 일을 두 줄이 되도록 아주 길게 적어서 고칠 때 크기를 확인합니다. 조금 더 길게 적습니다. 넓은 화면에서도 두 줄이 되게 더 길게 적습니다.');run(()=>{})}"""%LONG
BOX="k=>{const n=[...document.querySelectorAll('.sheet-cell')].find(n=>n.dataset.sheetKey===k&&n.offsetWidth);if(!n)return null;const card=n.closest('.vision,.goal,.life-vision-card,.recrow,tr')||n.parentElement,ta=n.querySelector('textarea'),z=n.getBoundingClientRect().height/(n.offsetHeight||1);return {h:n.getBoundingClientRect().height,card:card.getBoundingClientRect().height,scroll:ta?ta.scrollHeight-ta.clientHeight:0,font:getComputedStyle(ta||n.querySelector('.sheet-text')||n).fontSize}}"
def probe(page,name,keys,scrolls=False):
    bad=[]
    for k in keys:
        a=page.evaluate(BOX,k)
        if not a: bad.append((k,'없음')); continue
        page.evaluate("k=>[...document.querySelectorAll('.sheet-cell')].find(n=>n.dataset.sheetKey===k&&n.offsetWidth).sheetBegin()",k); page.wait_for_timeout(120); c=page.evaluate(BOX,k)
        page.keyboard.press('Escape'); page.wait_for_timeout(80); z=page.evaluate(BOX,k)
        if abs(a['h']-c['h'])>2 or abs(a['card']-c['card'])>2 or c['scroll']>1 and not scrolls or a['font']!=c['font'] or abs(a['h']-z['h'])>1: bad.append((k,{x:(round(a[x],1) if x!='font' else a[x],round(c[x],1) if x!='font' else c[x]) for x in a}))
    ok(name+' (%d칸)'%len(keys),keys and not bad,bad[:6])
keysof=lambda page,rx:page.evaluate("r=>[...document.querySelectorAll('.sheet-cell')].filter(n=>n.offsetWidth&&new RegExp(r).test(n.dataset.sheetKey)).map(n=>n.dataset.sheetKey)",rx)
def road(page,where):
    for name,rx in [('27년 모습, 평범한 하루','^vision-text:'),('카드 제목','^vision-title:'),('목표 내용','^goal-text:'),('목표 제목','^goal-title:'),('묶음 제목','^road-group:')]: probe(page,where+' '+name,keysof(page,rx))
pg.goto(O+'/'); pg.wait_for_timeout(1500); pg.evaluate(SEED); pg.evaluate("lifeVisionExpanded=true;renderAll()"); pg.wait_for_timeout(400)
road(pg,'홈'); probe(pg,'홈 원하는 삶',keysof(pg,'^ultimate-life-vision|^ui:life-vision'))
pg.dblclick('#road-vision>div.roadfield'); pg.wait_for_timeout(150); h0=pg.evaluate("document.querySelector('#road-vision').offsetHeight"); pg.keyboard.press('Control+End'); [ (pg.keyboard.press('Shift+Enter'),pg.keyboard.type('늘어난 줄')) for _ in range(5)]; pg.wait_for_timeout(200)
r=pg.evaluate("(()=>{const t=document.querySelector('#road-vision textarea');return [t.scrollHeight-t.clientHeight,document.querySelector('#road-vision').offsetHeight]})()"); ok('줄을 더 쓰면 칸도 늘어남',r[0]<=1 and r[1]>h0,(h0,r)); pg.keyboard.press('Escape')
pg.set_viewport_size({'width':1100,'height':1120}); pg.reload(); pg.wait_for_timeout(1800); road(pg,'좁은 창')
pg.evaluate("$('calendar-workspace-toggle').click()"); pg.wait_for_timeout(700); road(pg,'12개월 옆')
pg.evaluate("yearShow({mode:'quarter',month:yearMonths()[0]})"); pg.wait_for_timeout(300)
def swap(name,view,edit,open_=None):
    h=lambda q:pg.evaluate("q=>document.querySelector(q)?.getBoundingClientRect().height",q); a=h(view); pg.click(open_ or view); pg.wait_for_timeout(200); c=h(edit); s=pg.evaluate("q=>{const t=document.querySelector(q+' textarea');return t?t.scrollHeight-t.clientHeight:99}",edit); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); ok(name,a and c and abs(a-c)<=2 and s<=1,(a,c,s))
swap('12개월 목표','.year-item[data-year]','.year-item.is-editing','.year-item[data-year] .year-text')
pg.evaluate("yearShow({mode:'bucket'})"); pg.wait_for_timeout(300); swap('버킷리스트','.bucket-row','.bucket-row','.bucket-title')
pg.evaluate("$('home-toggle').click()"); pg.wait_for_timeout(500)
# the score dialog
pg.evaluate("openLifeScore()") if pg.evaluate("typeof openLifeScore==='function'") else pg.click('text=점수 기록'); pg.wait_for_timeout(600)
D="k=>{const n=document.querySelector('#dialog [data-life-score-field=\"'+k+'\"]');const t=n?.querySelector('textarea');return n?[n.getBoundingClientRect().height,t?t.scrollHeight-t.clientHeight:0]:null}"
bad=[]
for k in pg.evaluate("[...document.querySelectorAll('#dialog [data-life-score-field]')].filter(n=>n.offsetWidth).map(n=>n.dataset.lifeScoreField)"):
    a=pg.evaluate(D,k); pg.evaluate("k=>document.querySelector('#dialog [data-life-score-field=\"'+k+'\"]').click()",k); pg.wait_for_timeout(80); c=pg.evaluate(D,k); pg.keyboard.press('Escape'); pg.wait_for_timeout(60)
    if abs(a[0]-c[0])>2 or c[1]>1: bad.append((k,a,c))
ok('점수 기록 창',not bad,bad[:5]); pg.evaluate("$('dialog').close()")
# daily record, fixed rows and wrapped rows
for wrap in ('fixed','wrap'):
    pg.evaluate("w=>{data.settings.dailyHidden=false;data.settings.dailyFull=true;data.settings.recordWrap=w;const c=data.categories[0].id;M.applyCell(data,M.today(),c,M.planCell(data,M.today(),c,'기록 첫 줄\\n둘째 줄\\n셋째 줄\\n넷째 줄\\n다섯째 줄\\n여섯째 줄'));run(()=>{})}",wrap); pg.wait_for_timeout(600)
    k=pg.evaluate("'daily:'+M.today()+':'+data.categories[0].id"); probe(pg,'날짜별 기록 '+wrap,[k],wrap=='fixed')
pg.evaluate("data.settings.dailyFull=false;data.settings.recordWrap='fixed';run(()=>{})")
c2=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,timezone_id='Asia/Seoul',locale='ko-KR'); p=c2.new_page(); c2.route('**/*',lib._route); lib.pg=p; p.on('pageerror',lambda e:errs.append(str(e))); p.goto(O+'/'); p.wait_for_timeout(1800); p.evaluate(SEED); p.evaluate("setPhoneTab('road')"); p.wait_for_timeout(500)
for seg,name in (('vision','휴대폰 27년 모습'),('ideal','휴대폰 평범한 하루'),('goals','휴대폰 목표')):
    p.tap('#phone-seg [data-seg=%s]'%seg); p.wait_for_timeout(500); probe(p,name,keysof(p,'^vision-text:|^goal-text:'))
finish()
