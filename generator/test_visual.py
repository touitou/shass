#!/usr/bin/env python3
"""Test visuel smartphone : image + cartographie générées, clic sur un
segment ayant Guemara+Rachi+Tosfot, captures avant/après."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def page_html(stem, side):
    m = json.load(open(f"output/{stem}.json"))[side]
    rects = ""
    for it in m["items"]:
        for x, y, w, h in it["lines"]:
            rects += (f'<rect class="{it["id"][0]}" data-anchor="{it["anchor"]}" '
                      f'x="{x*100}%" y="{y*100}%" width="{w*100}%" height="{h*100}%"/>')
    return f"""<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<style>body{{margin:0;background:#eae7df}}#wrap{{position:relative;width:100%}}
img{{width:100%;display:block}}svg{{position:absolute;inset:0;width:100%;height:100%}}
rect{{fill:transparent;mix-blend-mode:multiply;cursor:pointer}}
rect.g.on{{fill:#ffde06;fill-opacity:.24}}rect.r.on{{fill:#40e37e;fill-opacity:.24}}
rect.t.on{{fill:#48aaff;fill-opacity:.24}}</style>
<div id=wrap><img src="output/{stem}{side}.webp"><svg>{rects}</svg></div>
<script>document.querySelectorAll('rect').forEach(r=>r.onclick=()=>{{
document.querySelectorAll('rect').forEach(t=>t.classList.toggle('on',t.dataset.anchor===r.dataset.anchor))}})</script>"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--no-sandbox"])
    for stem, side in [("temurah8","a"),("kiddushin22","b"),("nazir24","a")]:
        m = json.load(open(f"output/{stem}.json"))[side]
        anchors = {}
        for it in m["items"]:
            anchors.setdefault(it["anchor"], set()).add(it["id"][0])
        target = next(a for a, t in anchors.items() if t == {"g","r","t"})
        Path(".test.html").write_text(page_html(stem, side))
        p = b.new_page(viewport={"width":390,"height":844}, has_touch=True)
        p.goto(Path(".test.html").resolve().as_uri())
        p.wait_for_timeout(800)
        assert p.locator("rect.on").count() == 0
        p.screenshot(path=f"capture-{stem}{side}-initial.png")
        p.locator(f'rect.g[data-anchor="{target}"]').first.tap()
        p.wait_for_timeout(300)
        on = p.evaluate("() => [...document.querySelectorAll('rect.on')].map(r=>r.className.baseVal)")
        print(stem+side, "ancre", target, "zones éclairées", {c: on.count(c) for c in set(on)})
        assert {c.split()[0] for c in on} == {"g","r","t"}
        p.screenshot(path=f"capture-{stem}{side}-clic.png")
        p.close()
    b.close()
print("OK")
