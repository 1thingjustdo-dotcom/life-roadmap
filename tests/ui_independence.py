"""독립 준비 opened from the roadmap menu: records, reload, restore, a second tab, and a failed login."""
from lib import *
# The page's content security policy forbids wait_for_function, so conditions are polled.
def till(page,js,t=15):
    e=time.time()+t
    while time.time()<e:
        if page.evaluate(js): return True
        page.wait_for_timeout(150)
    raise Exception('기다렸지만 되지 않음: '+js)
OPEN="!document.body.classList.contains('locked')"
pg.goto(O+'/'); pg.wait_for_timeout(1500); pg.click('#more-toggle'); pg.wait_for_timeout(200); ok('메뉴에 있음',pg.is_visible('#independence-menu'))
with pg.expect_popup() as w: pg.click('#independence-menu')
q=w.value; q.on('pageerror',lambda e:errs.append(str(e))); q.on('dialog',lambda d:d.accept()); till(q,OPEN)
ok('따로 로그인하지 않고 열림',q.locator('.shell').is_visible() and q.locator('#pin,#pair,#logout').count()==0)
done=lambda n=1:till(q,"(t=>/저장 완료/.test(t)&&+t.match(/v(\\d+)$/)[1]>=%d)(document.getElementById('saveStatus').textContent)"%n)
done(); q.fill('#fund','1234'); q.wait_for_timeout(900); done(2)
q.click('[data-view=criteria]'); q.click('#addProperty'); q.wait_for_timeout(900); done(3); n=q.evaluate("state.properties.length"); q.reload(); till(q,OPEN); q.wait_for_timeout(500)
ok('다시 열어도 유지',q.evaluate("[state.fund,state.properties.length]")==['1234',n] or q.evaluate("String(state.fund)")=='1234',q.evaluate("state.fund"))
ok('이 브라우저에 읽을 수 있는 기록을 남기지 않음','1234' not in q.evaluate("JSON.stringify(Object.entries(localStorage).filter(([k])=>k.startsWith('independence')))"))
q2=cx.new_page(); q2.goto(O+'/independence'); q2.wait_for_timeout(1200); ok('두 번째 탭은 막음','다른 탭에 열려' in q2.inner_text('#msg')); q2.close()
q.click('#devices'); till(q,"document.querySelectorAll('#versions option').length>1"); q.select_option('#versions','1')
with q.expect_download(): q.click('#restore')
q.wait_for_timeout(1500); ok('이전 기록 복원',str(q.evaluate("state.fund"))!='1234',q.evaluate("state.fund")); q.screenshot(path=S+'independence.png')
q.evaluate("()=>setTimeout(()=>document.getElementById('toRoadmap').click(),60)"); pg.wait_for_timeout(500); ok('로드맵으로 돌아가기',q.is_closed())
cx.route('**/api/independence/**',lambda r:r.fulfill(status=403,body='{}')); q=cx.new_page(); q.goto(O+'/independence'); q.wait_for_timeout(1200); ok('로그인이 끊기면 안내','불러오지 못했습니다' in q.inner_text('#msg')); q.close()
finish()
