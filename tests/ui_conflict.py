"""An upload whose answer is lost is not another device's edit; a real conflict can be settled with this device's records (V5.67)."""
from lib import *
from lib import _route
lose=[False];cut=[False];cut2=[False]
def state(r):
    if cut[0]: return r.abort()
    if r.request.method=='PUT' and lose[0]:
        q=r.request; h={k:v for k,v in q.all_headers().items() if not k.startswith(':')}; h['origin']=O
        urllib.request.urlopen(urllib.request.Request(U+'/api/state',data=q.post_data_buffer,headers=h,method='PUT')).read(); return r.abort()
    _route(r)
def until(p,f,t=30):
    e=time.time()+t
    while time.time()<e:
        if f(): return True
        p.wait_for_timeout(300)
    return False
memo="t=>{const k='task:'+data.tasks[data.tasks.length-1].id;M.setDetail(data,k,[{id:'m1',type:'text',text:t}]);save()}"
saved=lambda p:until(p,lambda:p.evaluate("cloudStatus")=='저장 완료')
info=lambda p:p.evaluate("[cloudStatus,cloudError,cloudMeta?.revision,cloudRemoteRevision]")
server=lambda p:p.evaluate("fetch('/api/state').then(r=>r.json()).then(r=>r.data.details['task:'+data.tasks[data.tasks.length-1].id]?.blocks?.[0]?.text)")
def same(p,t): p.wait_for_timeout(2500); return saved(p) and server(p)==t
pg.goto(O+'/'); pg.wait_for_timeout(1500); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(1500)
pg.evaluate("()=>{M.assign(data,M.addTask(data,data.categories[0].id,'메모 있는 일').id,M.today());save()}"); pg.evaluate(memo,'첫 문장'); ok('메모 저장',same(pg,'첫 문장'),info(pg))
pg.route('**/api/state',state); lose[0]=True; pg.evaluate(memo,'첫 문장, 둘째 문장'); ok('올라갔는데 답을 못 받음',until(pg,lambda:'실패' in pg.evaluate("cloudStatus"),15),info(pg)); 
pg.evaluate(memo,'첫 문장, 둘째 문장, 셋째 문장'); lose[0]=False; pg.reload(); pg.wait_for_timeout(1500)
ok('이어서 쓴 메모가 충돌 없이 저장',same(pg,'첫 문장, 둘째 문장, 셋째 문장') and not pg.evaluate("cloudBlocked"),info(pg))
ok('보관한 전송본은 지워짐',pg.evaluate("localStorage.getItem('life-roadmap:cloud:sent:v1')") is None)
# a second device really edits the same memo
keep=pg.evaluate("Object.fromEntries(Object.entries(localStorage))")
c2=b.new_context(viewport={'width':1200,'height':900},timezone_id='Asia/Seoul',locale='ko-KR'); c2.route('**/*',lambda r:r.abort() if cut2[0] and '/api/state' in r.request.url else _route(r)); p2=c2.new_page(); p2.on('dialog',lambda d:d.accept())
p2.goto(O+'/robots.txt'); p2.evaluate("k=>{for(const [a,v] of Object.entries(k))localStorage.setItem(a,v)}",keep); p2.goto(O+'/'); p2.wait_for_timeout(1500)
cut[0]=True; pg.evaluate(memo,'PC에서 고침'); p2.evaluate(memo,'휴대폰에서 고침')
ok('다른 기기 저장',same(p2,'휴대폰에서 고침'),info(p2)); cut2[0]=True; p2.evaluate(memo,'휴대폰에만 있는 메모'); cut[0]=False; pg.wait_for_timeout(6000)
ok('진짜 충돌은 여전히 멈추고 물어봄',until(pg,lambda:pg.evaluate("cloudBlocked"),20) and server(pg)=='휴대폰에서 고침',info(pg))
pg.evaluate("openCloud()"); pg.click('#dialog button:has-text("기록 비교")'); pg.wait_for_timeout(1500); print('  창:',pg.inner_text('#dialog')[:900]); pg.screenshot(path=S+'compare.png')
pg.click('#dialog button:has-text("이 기기 기록으로 서버 교체")'); ok('이 기기 기록으로 교체하면 다시 저장됨',same(pg,'PC에서 고침') and not pg.evaluate("cloudBlocked"),info(pg))
ok('교체 전 서버 기록이 백업에 남음',pg.evaluate("recoveryList().then(l=>l.some(x=>x.kind==='cloud-conflict-server'&&x.raw.includes('휴대폰에서 고침')))"))
# the other device then takes over the server's records; what it had stays in its own backup
cut2[0]=False; ok('휴대폰도 멈추고 물어봄',until(p2,lambda:p2.evaluate("cloudBlocked"),20),info(p2))
p2.evaluate("openCloud()"); p2.click('#dialog button:has-text("클라우드 불러오기")'); p2.wait_for_timeout(3000)
ok('불러오면 PC와 같아지고 저장됨',same(p2,'PC에서 고침') and p2.evaluate("M.noteBlocks(data,'task:'+data.tasks[data.tasks.length-1].id)[0].text")=='PC에서 고침' and not p2.evaluate("cloudBlocked"),info(p2))
ok('불러오기 전 휴대폰 기록이 백업에 남음',p2.evaluate("recoveryList().then(l=>l.some(x=>x.raw.includes('휴대폰에만 있는 메모')))"))
finish()
