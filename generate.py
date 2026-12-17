"""Prepare a daf in a staging directory. Only previously reviewed maps can be served."""

import argparse, json, shutil
from pathlib import Path
from engine import source
from engine.catalog import parse, volume_info
from engine.search import locate
from engine.build import recognize, normalize, build
from rapidfuzz.fuzz import partial_ratio_alignment
import numpy as np
import cv2


def get(folder, kind, book, n, side):
    path = folder / f"{kind}-{side}.json"
    if not path.exists():
        r = source.fetch(
            f'https://www.sefaria.org/api/{kind}/{book.replace(" ","_")}.{n}{side}'
        ).json()
        if kind == "texts" and r.get("ref") != f"{book} {n}{side}":
            raise ValueError("Unexpected Sefaria page")
        if kind == "links" and not isinstance(r, list):
            raise ValueError("Links unavailable")
        path.write_text(json.dumps(r, ensure_ascii=False))
    return json.loads(path.read_text())


def suggest(words, refs, width, height):
    # Score complete strings in the RTL OCR stream. No publication from proposals.
    stream = ""
    positions = []
    for word in words:
        chars = normalize(word["text"])
        positions.extend([word] * len(chars))
        stream += chars
    cursor = 0
    for ref, text, anchor in refs:
        target = normalize(text)
        if len(target) < 12:
            continue
        offset = cursor if not anchor else 0
        match = partial_ratio_alignment(target, stream[offset:], score_cutoff=85)
        if not match:
            continue
        a, b = offset + match.dest_start, offset + match.dest_end
        if b - a < 0.9 * len(target):
            continue
        boxes = []
        last = None
        for word in positions[a:b]:
            if last is word:
                continue
            last = word
            boxes.append(
                [
                    round(int(word[k]) / d, 7)
                    for k, d in zip(
                        ("left", "top", "width", "height"),
                        (width, height, width, height),
                    )
                ]
            )
        # Spurious matches spanning two independent columns must be discarded.
        if any(
            abs(v[1] - u[1]) > 0.04 or v[1] < u[1] - 0.012
            for u, v in zip(boxes, boxes[1:])
        ):
            continue
        if not anchor:
            cursor = b
        yield dict(
            ref=ref, anchor=anchor, similarity=round(match.score, 1), words=boxes
        )


def prepare(q, recheck=False):
    volume, book, n, sides = parse(q)
    if (book, n, sides) == ("Kiddushin", 18, "b") and not recheck:
        print("https://touitou.github.io/shass/?daf=Kiddushin.18b")
        return
    if (book, n) == ("Nazir", 22) and not recheck:
        print("https://touitou.github.io/shass/?daf=22" + sides[0])
        return
    out = Path("staging") / book.replace(" ", "_") / str(n)
    out.mkdir(exist_ok=True, parents=True)
    if (book, n) == ("Nazir", 22):
        build(out)
        return
    source.configure(volume_info(volume))
    folder = source.CACHE / f"{book}-{n}"
    folder.mkdir(exist_ok=True)
    texts = [get(folder, "texts", book, n, s)["he"] for s in "ab"]
    index = locate(source.URL[:-4], source.CACHE, [" ".join(t) for t in texts])
    missing = [
        index + j
        for j, s in enumerate("ab")
        if s in sides and not (source.CACHE / f"{index+j}.pdf").exists()
    ]
    if missing:
        source.extract(missing)
    for j, side in enumerate("ab"):
        if side not in sides:
            continue
        leaf = index + j
        report = out / (side + ".review.json")
        if report.exists() and not recheck:
            print("Cached", report)
            continue
        links = get(folder, "links", book, n, side)
        refs = [(f"{book} {n}{side}:{k}", t, None) for k, t in enumerate(texts[j], 1)]
        refs.extend(
            (l["ref"], l["he"], l["anchorRef"])
            for l in links
            if l.get("category") == "Commentary"
            and isinstance(l.get("he"), str)
            and l["ref"].startswith(
                tuple(
                    f"{c} on {book} {n}{side}:"
                    for c in ("Rashi", "Tosafot", "Ran", "Rabbeinu Gershom")
                )
            )
        )
        im = source.render(leaf)
        gray = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
        words = recognize(gray, "page" + str(leaf), "3")
        candidates = list(suggest(words, refs, *im.size))
        print(side, leaf, len(candidates), "proposals for visual review")
        shutil.copyfile(source.CACHE / f"{leaf}.pdf", out / (side + ".pdf"))
        report.write_text(
            json.dumps(
                dict(
                    verified=False, source=source.URL, leaf=leaf, proposals=candidates
                ),
                ensure_ascii=False,
            )
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="+")
    parser.add_argument("--recheck", action="store_true")
    args = parser.parse_args()
    prepare(" ".join(args.query), args.recheck)
