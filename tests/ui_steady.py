"""Focus mode (3): the columns fit once and then stay still, with scroll bars that take width as on a Windows PC (V5.68)."""
import lib
from lib import *
from lib import _route,_exe,_p
b2=_p.chromium.launch(ignore_default_args=['--hide-scrollbars'],**({'executable_path':_exe} if _exe else {}))
FILL="""()=>{for(const x of ['가나다라마바 사아 자차 카타파 하가나 다라','가나다에 라마 바사 아자','가나다 라마바 사아자차 [카타파하 가나다 라마 바사아 자차카 파하]','가나 다라 마바사','가나다 라마·바사 아자 차카타 파하','가나다라 마바 사아 자 차카타파 하가나 다라 마바 [[사아자, 차카 타파 하가 나다라마바]','가나 다라마 바사 [아자차 카타 파 하가나 다라마 바사 아자 차카 타파 하가나 다라]'])dominoNew(data,x,'');
for(const x of ['가나 다라','가나다 라마 - 바사아 자차 카타파 하가나 다라마 바사','가나다라 마바'])addUncategorizedToday(data,M.today(),x);for(let i=0;i<9;i++)checklistWriteRule(data,'d'+i,{title:'일간 항목 '+i,source:'manual',unit:'check',target:1,days:[0,1,2,3,4,5,6],order:i,archived:false});data.settings.focusMode=true;data.settings.focusStrategy=true;run(()=>{})}"""
LINES="""m=>{const L=['가나다 라마바사 아자차 카타파하 가나다.','가나다 라마바 사아 자차 카타 파하 가나다 라마 바사아 자차카타 파하가. 나다 라마바 사아자 차카타 파하가 나다라 마바사 아자차 카타파 하가 나다라마 바사아 자차카.','가나 다라마바 사아자차 카타.'],t=Array.from({length:m},(_,i)=>L[i%3]+' '+i);productionWrite(data,'message',t.join('\\n\\n'));strategyWrite(data,'mindShown',t);save();renderAll()}"""
WATCH="""()=>new Promise(ok=>{const p=$('strategy-panel'),t=$('today-panel'),out=[],t0=performance.now();(function f(){requestAnimationFrame(()=>setTimeout(()=>{out.push([p.dataset.fit,p.style.getPropertyValue('--col-zoom'),p.clientWidth,p.scrollHeight,t.dataset.pack,t.clientWidth,t.scrollHeight].join('/'));performance.now()-t0<450?f():ok(new Set(out).size)},0))})()})"""
moving=[];p=None
for w,h,s in [(1366,911,1),(1440,902,1.1),(1536,947,1.1),(1920,950,1)]:
    if p: p.context.close()
    c=b2.new_context(viewport={'width':w,'height':h},device_scale_factor=s,timezone_id='Asia/Seoul',locale='ko-KR'); c.route('**/*',_route); p=c.new_page(); p.on('pageerror',lambda e:errs.append(str(e)))
    p.goto(O+'/'); p.wait_for_timeout(1200); p.evaluate(FILL); p.wait_for_timeout(400)
    for m in (1,2,3,4,5,8):
        p.evaluate(LINES,m); p.wait_for_timeout(300); n=p.evaluate(WATCH)
        if n>1: moving.append((w,h,s,m,n))
ok('맞춘 뒤에는 크기가 바뀌지 않음',not moving,moving)
p.evaluate(LINES,40); p.wait_for_timeout(600); over=p.evaluate("(()=>{const x=$('strategy-panel');x.scrollTop=1e6;return [x.scrollHeight>x.clientHeight+1,x.scrollTop>0,getComputedStyle(x).overflowY]})()")
ok('다 들어가지 않으면 스크롤 가능',over==[True,True,'auto'],over)
p.evaluate(LINES,1); p.wait_for_timeout(500); ok('다 들어가면 스크롤 막대 없음',p.evaluate("(()=>{const x=$('strategy-panel');return x.offsetWidth-x.clientWidth<=2&&x.scrollHeight<=x.clientHeight+1})()"))
p.screenshot(path=S+'steady.png')
p.evaluate("()=>{data.settings.focusMode=false;save();renderAll()}"); p.wait_for_timeout(500); ok('다른 화면에는 남지 않음',p.evaluate("$('strategy-panel').style.overflowY")!='hidden' or p.evaluate("$('strategy-panel').closest('.list-mode')!=null&&$('strategy-panel').scrollHeight<=$('strategy-panel').clientHeight+1"))
b2.close(); finish()
