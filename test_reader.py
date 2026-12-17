import os
from playwright.sync_api import sync_playwright


def test_reader():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("CHROME"), args=["--no-sandbox"]
        )
        for width, height in [(1280, 900), (390, 844), (820, 1024)]:
            p = browser.new_page(
                viewport={"width": width, "height": height}, has_touch=width < 1000
            )
            p.set_default_timeout(7000)
            p.on("pageerror", lambda e: print(e))
            p.goto(os.getenv("SITE", "http://localhost:8080/"))

            def hit(key):
                r = p.locator(f'[id="{key}"] rect').first
                if width < 1000:
                    r.tap()
                else:
                    r.click()

            def check(s):
                p.wait_for_function(
                    f'document.querySelector("img").src.endsWith("{s}.webp") && document.querySelector("img").naturalWidth===2760'
                )
                assert p.evaluate(
                    """()=>{const i=document.querySelector('img').getBoundingClientRect(),v=document.querySelector('#layer').getBoundingClientRect();return ['x','y','width','height'].every(k=>Math.abs(i[k]-v[k])<0.1)}"""
                )

            for s in "ab":
                p.click("#" + s)
                check(s)
                hit("g" + s + "3")
                assert p.locator("g.on").count() == (4 if s == "a" else 5)
                if width == 1280:
                    p.screenshot(path="/tmp/" + s + "test.png")
                for kind in "rt":
                    p.click("#clear")
                    hit(kind + s + "3:1")
                    assert p.locator("#g" + s + "3.on").count()
                p.click("#plus")
                check(s)
                hit("g" + s + "4")
                p.locator("#g" + s + "5 rect").first.click(modifiers=["Shift"])
                assert p.locator(".g.on").count() == 2
                p.reload()
                check(s)
                assert p.locator(".g.on").count() == 2
                p.click("#clear")
                assert not p.locator(".on").count()
            hit("gb1")
            assert p.locator('.t.on').count()==1
            p.click('#more')
            p.select_option('#edition','vilna')
            p.click("#across")
            p.wait_for_function("document.querySelector('img').naturalWidth===3284")
            assert p.locator(".t.on").count() == 1
            hit("tb1:1")
            p.click("#across")
            p.wait_for_function("document.querySelector('img').naturalWidth===3284")
            assert p.locator("#gb1.on").count()
            if os.getenv('HB'):
                p.click('#more')
                p.set_input_files('#files',['41.pdf','42.pdf'])
                p.wait_for_function("document.querySelector('img').naturalWidth===2496")
                for s in 'ab':
                    p.click('#'+s)
                    hit('g'+s+'3')
                    assert p.locator('.t.on').count()==1
                    if width==1280: p.screenshot(path='local'+s+'.png')
            print(width, "OK", flush=True)
            p.close()
        browser.close()


if __name__ == "__main__":
    test_reader()
