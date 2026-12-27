"""One picture of the roadmap with invented data, for showing a change before and after.
Usage: bash tests/run.sh shot OUT.png "JavaScript to open the screen" [phone|dark]   (ROOT=/other/checkout/ shows another version)"""
import sys
from lib import *
out,js,mode=sys.argv[1],sys.argv[2] if len(sys.argv)>2 else '',sys.argv[3:]
if 'phone' in mode: pg.set_viewport_size({'width':390,'height':844})
st('?token=TESTKEY'); pg.goto(O+'/'); pg.wait_for_timeout(1800); pg.evaluate("cloudPush(true)"); pg.wait_for_timeout(800)
if 'dark' in mode: pg.evaluate("$('theme-toggle').click()")
if js: pg.evaluate(js); pg.wait_for_timeout(1500)
pg.screenshot(path=out); print(out,errs or ''); quit()
