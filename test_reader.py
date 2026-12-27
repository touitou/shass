import os
from playwright.sync_api import sync_playwright

def test_reader():
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv("CHROME"),args=["--no-sandbox"])
        p=b.new_page()
        site=os.getenv("SITE","http://localhost:8080/")
        p.goto(site+"?daf=22a#b2")
        assert "expiré" in p.inner_text("body") and not p.locator("img").count()
        p.click("p a")
        p.wait_for_selector("#ga1")
        assert p.title()=="תמורה ז ע״א"
        b.close()
if __name__=="__main__":test_reader()
