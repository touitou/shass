"""Locate candidates by text, independently of pagination offsets."""

import gzip, json
from concurrent.futures import ThreadPoolExecutor
from engine.source import fetch
from engine.build import normalize


def grams(t):
    s = normalize(t)
    return {s[i : i + 6] for i in range(len(s) - 5)}


def locate(base, folder, text):
    def load(suffix):
        p = folder / suffix
        if not p.exists():
            data = fetch(base + "_hocr_" + suffix + ".gz").content
            p.write_bytes(gzip.decompress(data))
        return p.read_text()

    with ThreadPoolExecutor(2) as pool:
        idx, raw = pool.map(load, ["pageindex.json", "searchtext.txt"])
    targets = [grams(t) for t in text]
    scores = []
    for i, (a, b, *_) in enumerate(json.loads(idx)):
        page = grams(raw[a:b])
        scores.append([len(page & t) for t in targets])
    best, second = sorted(
        ((s[0] + scores[i + 1][1], i) for i, s in enumerate(scores[:-1])), reverse=True
    )[:2]
    print("Best two leaves (shared six-character sequences, leaf)", best, second)
    if best[0] < 20 or best[0] < second[0] * 1.6:
        raise ValueError("Ambiguous leaf, review required")
    return best[1]
