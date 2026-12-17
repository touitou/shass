"""Check coverage, unique references, alignment margins and page bounds offline."""

import json
from pathlib import Path
from collections import Counter
from engine.catalog import parse
from PIL import Image
import fitz

assert parse("בבא קמא כג") == (12, "Bava Kamma", 23, "ab")
assert parse("Bava Metzia 21") == (13, "Bava Metzia", 21, "ab")
assert parse("Berakhot 2a") == (1, "Berakhot", 2, "a")
assert parse("נזיר כב:") == (9, "Nazir", 22, "b")
pages = json.loads(Path("nazir22.json").read_text())
items = [i for p in pages.values() for i in p["items"]]
assert Counter(i["id"][0] for i in items) == {"g": 15, "r": 21, "t": 10}
assert len({i["ref"] for i in items}) == len(items)
for s, p in pages.items():
    with fitz.open(s + ".pdf") as doc:
        assert (
            doc[0].get_images()[0][2:4]
            == Image.open(s + ".webp").size
            == (p["width"], p["height"])
        )
    for i in p["items"]:
        assert i["margin"] > 15 and i["lines"]
        assert any(g["id"] == "g" + i["anchor"] for g in items)
        assert i["anchor"][0] == s or (s == "a" and i["id"] == "tb1:1")
        for x, y, w, h in i["lines"]:
            assert 0 <= x < x + w <= 1 and 0 <= y < y + h <= 1
print("46 references checked")

for name in ['clean','local']:
    edition=json.loads(Path(name+'.json').read_text())
    zones=[z for p in edition.values() for z in p['items']]
    assert len(zones)==46
    assert {(z['id'],z['ref'],z['anchor']) for z in zones}=={(z['id'],z['ref'],z['anchor']) for z in items}
    for z in zones:
        assert z['lines']
        for x,y,w,h in z['lines']:
            assert 0<=x<x+w<=1 and 0<=y<y+h<=1
    if name=='clean':
        for side,p in edition.items():
            assert Image.open('clean-'+side+'.webp').size==(p['width']*5,p['height']*5)
    print(name,'OK')
