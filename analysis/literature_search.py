"""Replay the September query into a separate export. No inferred citations."""
from datetime import date
from pathlib import Path
import urllib.request, urllib.parse, json, xml.etree.ElementTree as ET, time, sys
UA={'User-Agent':'sok-lit-search/1.0 (mailto:research@example.org)'}
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
out=[]
A='(abs:"bot detection" OR abs:"bot mitigation" OR abs:"anti-automation" OR abs:"browser fingerprinting" OR abs:CAPTCHA) AND (abs:attestation OR abs:cost OR abs:economics OR abs:architecture OR abs:"CAPTCHA solving" OR abs:"vision-language model" OR abs:VLM OR abs:"web agent" OR abs:"computer-use agent" OR abs:"GUI agent")'
u='http://export.arxiv.org/api/query?'+urllib.parse.urlencode({'search_query':A,'start':0,'max_results':500})
r=ET.fromstring(get(u)); ns={'a':'http://www.w3.org/2005/Atom'}
tot=r.find('{http://a9.com/-/spec/opensearch/1.1/}totalResults').text
for e in r.findall('a:entry',ns):
    out.append(dict(source='arXiv',id='arXiv:'+e.find('a:id',ns).text.split('/abs/')[-1],title=' '.join(e.find('a:title',ns).text.split()),year=e.find('a:published',ns).text[:4],query=A))
print('arxiv',tot,len(out))
S='("bot mitigation" | "bot detection" | "anti-automation" | "browser fingerprinting" | CAPTCHA) + (attestation | cost | economics | architecture | "CAPTCHA solving" | "vision-language model" | VLM | "web agent" | "computer-use agent" | "GUI agent")'
n0=len(out); tok=None; stot=None
while True:
    p={'query':S,'fields':'title,year,externalIds,venue'}
    if tok: p['token']=tok
    for i in range(5):
        try: j=json.loads(get('https://api.semanticscholar.org/graph/v1/paper/search/bulk?'+urllib.parse.urlencode(p))); break
        except Exception as ex: print('s2 retry',ex,file=sys.stderr); time.sleep(5*(i+1))
    else: raise SystemExit("incomplete Semantic Scholar result")
    stot=j.get('total')
    for d in j.get('data',[]):
        ids=d.get('externalIds') or {}
        pid=('doi:'+ids['DOI']) if ids.get('DOI') else ('arXiv:'+ids['ArXiv']) if ids.get('ArXiv') else 's2:'+d['paperId']
        out.append(dict(source='SemanticScholar',id=pid,title=d['title'],year=str(d.get('year') or ''),query=S))
    tok=j.get('token')
    if not tok or len(out)-n0>=3000: break
    time.sleep(1.5)
print('s2',stot,len(out)-n0)


# Retain source records, including duplicates. Study-family decisions need human review.
target = Path(__file__).resolve().parents[1] / "build" / f"search-{date.today()}.json"
target.parent.mkdir(exist_ok=True)
with target.open("x") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(target)
