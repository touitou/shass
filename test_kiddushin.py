import os
from playwright.sync_api import sync_playwright

def test_kiddushin():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROME"),args=["--no-sandbox"])
        for width in (1280,390,820):
            p=browser.new_page(viewport={"width":width,"height":850},has_touch=width<1000)
            p.set_default_timeout(6000)
            p.goto(os.getenv("SITE","http://localhost:8080/")+"?daf=Kiddushin.18b#b2")
            p.wait_for_function("document.querySelector('img').naturalWidth===2760")
            assert p.locator("g.on").count()==5
            assert p.locator("g").count()==34
            assert p.evaluate("""()=>[...document.querySelectorAll('g')].every(g=>{
                g.firstElementChild.dispatchEvent(new MouseEvent('click',{bubbles:true}))
                return [...document.querySelectorAll('g')].every(t=>t.classList.contains('on')===(g.dataset.key===t.dataset.key))
            })""")
            p.click('#clear')
            t=p.locator('[id="tb2:1"] rect').first
            t.tap() if width<1000 else t.click()
            assert p.locator('#gb2.on').count()==1
            if width==1280:p.screenshot(path='/tmp/kiddushin.png')
            p.click('#plus')
            p.locator('[id="rb4:1"] rect').first.click()
            assert p.locator('#gb4.on').count()==1
            p.locator('#gb10 rect').first.click(modifiers=['Shift'])
            assert p.locator('g.g.on').count()==7
            p.reload()
            p.wait_for_selector('#gb10.on')
            p.keyboard.press('ArrowRight')
            assert p.locator('g.g.on').count()==7
            p.click('#more')
            p.click('#other')
            p.wait_for_selector('#ga1')
            p.close()
            print(width,'OK',flush=True)
        browser.close()
if __name__=='__main__':test_kiddushin()
