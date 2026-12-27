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

for path in Path(".").glob("*.json"):
    if path.name=="local.json":continue
    for side,page in json.loads(path.read_text()).items():
        items=page["items"]
        assert len(set(i["id"] for i in items))==len(items)
        assert Image.open(path.stem+side+".webp").size==(page["width"]*5,page["height"]*5)
        for i in items:
            assert i["lines"] and any(g["id"]=="g"+i["anchor"] for g in items)
            for x,y,w,h in i["lines"]:
                assert 0<=x<x+w<=1.000001 and 0<=y<y+h<=1.000001
