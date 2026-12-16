from pathlib import Path
import os, json, re, subprocess, csv, io, hashlib
import cv2
import numpy as np
from rapidfuzz.fuzz import ratio
from engine.source import fetch, extract, render, CACHE
from engine.nazir22 import layout


def normalize(text):
    return (
        re.sub("[^א-ת]", "", re.sub("<[^>]+>", "", text))
        .replace("תאשמע", "תש")
        .replace("ואחרכך", "ואחכ")
        .replace("סלקאדעתך", "סד")
        .replace("רביאלעזר", "רא")
    )


def references():
    folder = Path("cache/text")
    folder.mkdir(exist_ok=True, parents=True)
    refs = {}
    for side in "ab":

        def get(kind):
            file = folder / (side + ("l" if kind == "links" else "") + ".json")
            if not file.exists():
                result = fetch(
                    f"https://www.sefaria.org/api/{kind}/Nazir.22{side}"
                ).json()
                file.write_text(json.dumps(result, ensure_ascii=False))
            return json.loads(file.read_text())

        page = get("texts")
        assert page["ref"] == "Nazir 22" + side
        for i, t in enumerate(page["he"], 1):
            key = side + str(i)
            refs["g" + key] = (page["ref"] + ":" + str(i), key, t)
        for link in get("links"):
            m = re.fullmatch(
                r"(Rashi|Tosafot) on Nazir 22([ab])(\d*):(\d+):(\d+)", link["ref"]
            )
            if not m or m[2] != side:
                continue
            key = side + m[4]
            if link["anchorRef"] != refs["g" + key][0]:
                continue
            refs[m[1][0].lower() + key + ":" + m[5]] = (link["ref"], key, link["he"])
    return refs


def recognize(img, key, mode="6"):
    path = Path("cache") / (key + "-" + hashlib.sha256(img).hexdigest()[:12] + ".tsv")
    if not path.exists():
        out = subprocess.run(
            [
                "tesseract",
                "stdin",
                "stdout",
                "-l",
                "heb",
                "--psm",
                mode,
                "-c",
                "tessedit_create_tsv=1",
            ],
            input=cv2.imencode(".png", img)[1].tobytes(),
            env={**os.environ, "OMP_THREAD_LIMIT": "1"},
            capture_output=True,
        )
        if out.returncode:
            raise RuntimeError(out.stderr)
        path.write_bytes(out.stdout)
    return [
        w
        for w in csv.DictReader(
            io.StringIO(path.read_text()), delimiter="\t", quoting=csv.QUOTE_NONE
        )
        if w["level"] == "5"
    ]


def measure(gray, section):
    rows, starts = layout[section]
    scale = gray.shape[1] / 900
    by_id = {}
    for n, (left, y, right, h) in enumerate(rows):
        cuts = [(x, k) for line, x, k in starts if line == n]
        if n and (not cuts or cuts[0][0] < right):
            cuts.insert(0, (right, current))
        for j, (r, current) in enumerate(cuts):
            l = cuts[j + 1][0] if j + 1 < len(cuts) else left
            x1, y1, x2, y2 = [
                round(q * scale) for q in (l, y - h * 0.49, r, y + h * 0.49)
            ]
            crop = gray[y1:y2, x1:x2]
            ink = (crop < 100).sum(axis=0)
            xs = np.flatnonzero(ink > 4)
            if not len(xs):
                raise ValueError((section, n))
            a, b = int(xs.min()), int(xs.max()) + 1
            by_id.setdefault(section[1] + current, []).append(
                (x1 + a, y1, b - a, y2 - y1)
            )
    return by_id


def ocr(gray, boxes, key):
    # Separate the lines with a white gutter so OCR does not merge columns.
    width = max(b[2] for b in boxes) + 40
    strips = []
    coords = []
    top = 0
    for x, y, w, h in boxes:
        strip = gray[y : y + h, x : x + w]
        bw = cv2.threshold(strip, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
        pad = width - w - 20
        strips.append(
            cv2.copyMakeBorder(bw, 9, 9, pad, 20, cv2.BORDER_CONSTANT, value=255)
        )
        coords.append((top, top + h + 18, x - pad, y - top - 9))
        top += h + 18
    words = recognize(np.vstack(strips), key)
    physical = []
    for word in words:
        x, y, w, h = [int(word[z]) for z in ["left", "top", "width", "height"]]
        _, _, dx, dy = next(c for c in coords if c[0] <= y + h / 2 < c[1])
        physical.append([word["text"], x + dx, y + dy, w, h, float(word["conf"])])
    return physical


def build(root=Path(".")):
    refs = references()
    pages = {}
    review = {}
    missing = [i for i in (288, 289) if not (CACHE / f"{i}.pdf").exists()]
    if missing:
        extract(missing)
    for i, side in enumerate("ab", 288):
        path = root / (side + ".webp")
        if not path.exists():
            render(i).save(path, quality=94, method=4)
        gray = cv2.imread(str(path), 0)
        h, w = gray.shape
        assert (w, h) == (3284, 5263)
        items = []
        for kind in "grt":
            for key, boxes in measure(gray, side + kind).items():
                ref, anchor, original = refs[key]
                words = ocr(gray, boxes, key)
                raw = " ".join(z[0] for z in words)
                score = round(ratio(normalize(raw), normalize(original)), 1)
                print(key, score, raw[:22], raw[-14:], flush=True)
                ranks = sorted(
                    (
                        (ratio(normalize(raw), normalize(v[2])), name)
                        for name, v in refs.items()
                        if name[0] == kind
                    ),
                    reverse=True,
                )
                margin = round(ranks[0][0] - ranks[1][0], 1)
                if (
                    ranks[0][1] != key
                    or margin < 15
                    or score < (90 if kind == "g" else 50)
                ):
                    raise ValueError(f"Review {key}: {ranks[:2]}")
                review[key] = words
                items.append(
                    dict(
                        id=key,
                        ref=ref,
                        anchor=anchor,
                        similarity=score,
                        margin=margin,
                        lines=[
                            [
                                round(x / w, 7),
                                round(y / h, 7),
                                round(dx / w, 7),
                                round(dy / h, 7),
                            ]
                            for x, y, dx, dy in boxes
                        ],
                    )
                )
        pages[side] = dict(width=w, height=h, leaf=i, items=items)
    assert set(review) == set(refs)
    Path("cache/words.json").write_text(json.dumps(review, ensure_ascii=False))
    (root / "candidate.json").write_text(
        json.dumps(pages, ensure_ascii=False, separators=(",", ":"))
    )


if __name__ == "__main__":
    build()
