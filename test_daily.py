import os
from playwright.sync_api import sync_playwright

def test_daily():
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROME'),args=['--no-sandbox'])
        for width in [1280,390,820]:
            p=b.new_page(viewport={'width':width,'height':860},has_touch=width<1000)
            p.set_default_timeout(6500)
            for name,num in [('Arakhin.34a',27),('Kiddushin.20a',57),('Arakhin.33a',58),('Arakhin.33b',62),('Nazir.23a',51),('Nazir.23b',45),('Kiddushin.19b',44),('Arakhin.32a',31),('Arakhin.32b',45),('Temurah.6a',40),('Temurah.6b',46),('Kiddushin.19a',40),('Kiddushin.18b',34),('22a',15),('22b',31)]:
                p.goto(os.getenv('SITE','http://localhost:8080/')+'?daf='+name)
                p.wait_for_function('document.querySelector("img").naturalWidth===2760')
                assert p.locator('g').count()==num
                assert p.evaluate("""()=>[...document.querySelectorAll('g')].every(g=>{
                  g.firstElementChild.dispatchEvent(new MouseEvent('click',{bubbles:true}))
                  return [...document.querySelectorAll('g')].every(t=>t.classList.contains('on')===(g.dataset.key===t.dataset.key))
                })""")
                p.click('#clear')
                t=p.locator('g.r rect' if name=='Arakhin.33b' else 'g.t rect').first
                t.tap() if width<1000 else t.click()
                assert p.locator('.g.on').count()==1
                if width==1280:p.screenshot(path='/tmp/'+name+'.png')
                p.click('#plus')
                p.locator('g.r rect').first.click()
                assert p.locator('.g.on').count()==1
                print(width,name,p.url,flush=True)
            for expired in ['Arakhin.30a','Arakhin.30b','Arakhin.31a','Arakhin.31b']:
                p.goto(os.getenv('SITE','http://localhost:8080/')+'?daf='+expired)
                p.wait_for_selector('p a')
                assert 'expiré' in p.inner_text('body') and not p.locator('img').count()
            p.close()
        b.close()
if __name__=='__main__':test_daily()
