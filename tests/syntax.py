"""Script syntax, one id per element, no leaked keys."""
import re,subprocess,sys,pathlib,collections
R=pathlib.Path(__file__).resolve().parent.parent;bad=0
def say(m):
    global bad;bad=1;print('실패 ',m)
for f in ['index.html','cloudflare/market.html','cloudflare/ideas.html','cloudflare/independence.html']:
    s=(R/f).read_text()
    for i,x in enumerate(re.findall(r'<script(?![^>]*src=)[^>]*>(.*?)</script>',s,re.S)):
        r=subprocess.run(['node','--check','-'],input=x,capture_output=True,text=True)
        if r.returncode:say(f+' '+r.stderr[:300])
    if f=='index.html':
        d=[k for k,v in collections.Counter(re.findall(r'<[a-z][^>]*?\sid="([^"]+)"',re.sub(r'<script.*?</script>','',s,flags=re.S))).items() if v>1]
        if d:say('같은 id '+str(d))
for f in [*R.glob('cloudflare/*.mjs'),R/'v11-model.js']:
    r=subprocess.run(['node','--check',str(f)],capture_output=True,text=True)
    if r.returncode:say(str(f.name)+' '+r.stderr[:300])
for f in R.rglob('*'):
    if f.is_file() and '.git' not in f.parts and f.name!='syntax.py' and re.search(rb'ghp_[A-Za-z0-9]{30}|github_pat_[A-Za-z0-9_]{40}|sk-[A-Za-z0-9-]{40}',f.read_bytes()):say('열쇠로 보이는 글 '+f.name)
print('통과  syntax' if not bad else '');sys.exit(bad)
