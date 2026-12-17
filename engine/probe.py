import json,re,sys
from rapidfuzz.fuzz import ratio
from collections import defaultdict
def load(s):
 book,leaf=s.split('_');f=book+' '+leaf
 refs={'g'+str(i):(f+':'+str(i),t) for i,t in enumerate(json.load(open('texts_'+s))['he'],1)}
 for l in json.load(open('links_'+s)):
  if l['ref'].startswith(('Rashi on '+f+':','Tosafot on '+f+':')):
   k=l['ref'][0].lower()+l['ref'].split(leaf+':')[1]
   assert l['anchorRef']==refs['g'+k[1:].split(':')[0]][0]
   refs[k]=(l['ref'],l['he'])
 d=json.load(open('kbounds'+s+'.json'))
 return refs,d
def norm(t):return re.sub('[^א-ת]','',re.sub('<[^>]*>','',t))
import os, tempfile, requests
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from playwright.sync_api import sync_playwright

def read(url):
    response=requests.get(url,timeout=45)
    response.raise_for_status()
    return response

def check_retention(today):
    ages=[0,6,7,8,9]
    used={n:today-timedelta(days=n) for n in ages}
    used[9]=today
    expired={n for n,d in used.items() if d<today-timedelta(days=7)}
    assert expired=={8}
    print('Retention simulation OK',flush=True)

today=datetime.now(ZoneInfo('America/Toronto')).date()+timedelta(days=1)
check_retention(today)
js=Path(__file__).with_name('measure.js').read_text()
with tempfile.TemporaryDirectory() as folder:
    os.chdir(folder)
    data=read(f'https://www.sefaria.org/api/calendars?year={today.year}&month={today.month}&day={today.day}').json()
    assert data['date']==str(today)
    entries={x['title']['en']:x['ref'] for x in data['calendar_items']}
    print(today,entries['Daf Yomi'],entries['Daf a Week'],flush=True)
    raw=read('https://www.oraysa.org/en/progress-calendar').text
    match=re.search(r'"data_id":"'+str(today)+r'"[^}]*?"content":',raw)
    assert match,'Oraysa calendar missing'
    rows=json.JSONDecoder().raw_decode(raw[match.end():])[0]
    assert rows
    print('Oraysa',[(x['page_name'],x['review']) for x in rows],flush=True)
    book,num=entries['Daf Yomi'].rsplit(' ',1)
    assert re.fullmatch(r'[A-Za-z ]+',book) and num.isdigit()
    leaf=num+'a'
    s=book+'_'+leaf
    for kind,params in [('texts','?context=0&commentary=0'),('links','?with_text=1')]:
        Path(kind+'_'+s).write_bytes(read(f'https://www.sefaria.org/api/{kind}/{book.replace(" ","_")}.{leaf}'+params).content)
    with sync_playwright() as pw:
        b=pw.chromium.launch()
        p=b.new_page(viewport={'width':1360,'height':1050},device_scale_factor=5)
        p.goto(f'https://talmud.dev/?tractate={book}&page={leaf}&lang=fr#daf',wait_until='domcontentloaded')
        p.wait_for_selector('.daf-root .daf-comm-piece .daf-word',timeout=45000)
        p.evaluate('document.fonts.ready')
        p.wait_for_timeout(1500)
        d=p.evaluate(js)
        Path('kbounds'+s+'.json').write_text(json.dumps(d))
        refs,_=load(s)
        words=defaultdict(list)
        for key,t,*coords in d['boxes']:
            words[key].append(t)
        scores={k:ratio(norm(t),norm(' '.join(words[k]))) for k,(_,t) in refs.items()}
        weak=[k for k,v in scores.items() if v<85]
        print(len(refs),'references, weak matches:',weak,flush=True)
        p.locator('.daf-root').screenshot(path='trial.png')
        from PIL import Image
        assert Image.open('trial.png').width>=2500
        assert len(refs)>0 and not weak,'Manual review required'
        b.close()
