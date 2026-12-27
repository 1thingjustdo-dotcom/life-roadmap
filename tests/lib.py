"""Shared start-up for the screen tests. run.sh starts the test server; every request from the page goes to it and nowhere else."""
import json,os,re,time,sys,shutil,urllib.request
from playwright.sync_api import sync_playwright
U='http://127.0.0.1:'+os.environ.get('PORT','8799');O='https://life-roadmap.test.workers.dev'
S=os.environ.get('SHOTS','/tmp/roadmap-shots')+'/';os.makedirs(S,exist_ok=True)
st=lambda q='':json.load(urllib.request.urlopen(U+'/__set'+q))
bad=0;errs=[]
def ok(n,c,x=''):
    global bad; print('PASS' if c else 'FAIL',n,'' if c else x); bad+=not c
def wait(f,t=20):
    e=time.time()+t
    while time.time()<e:
        v=f()
        if v: return v
        pg.wait_for_timeout(250)
    return None
def _route(r):
    q=r.request
    if not q.url.startswith(O): return r.abort()
    h={k:v for k,v in q.all_headers().items() if not k.startswith(':')}
    if q.method!='GET': h['origin']=O
    req=urllib.request.Request(U+q.url[len(O):],data=q.post_data_buffer,headers=h,method=q.method)
    try: z=urllib.request.urlopen(req)
    except urllib.error.HTTPError as e: z=e
    r.fulfill(status=z.status if hasattr(z,'status') else z.code,headers=dict(z.headers),body=z.read())
_p=sync_playwright().start()
_exe=os.environ.get('CHROME') or next((x for x in map(shutil.which,('google-chrome','chromium','chromium-browser')) if x),None)
b=_p.chromium.launch(**({'executable_path':_exe} if _exe else {}))
cx=b.new_context(viewport={'width':1500,'height':950},timezone_id='Asia/Seoul',locale='ko-KR',permissions=['clipboard-read','clipboard-write'])
cx.route('**/*',_route); pg=cx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
def quit(): b.close(); _p.stop()
def finish():
    ok('화면 오류 없음',not errs,errs[:3]); quit(); print('FAILED %d'%bad if bad else 'ALL PASS'); sys.exit(1 if bad else 0)
