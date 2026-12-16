"""Partial reads of an indexed Archive.org PDF. No full-download fallback."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import tempfile, re, os
import requests, fitz
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from PIL import Image

URL = "https://archive.org/download/Talmud_Bavli_Vilna_images/Talmud_Bavli_Vilna_A_V09_Nedarim_Nazir_1884_images.pdf"
SIZE = 294696732
MD5 = "1d1c39628fcf524241002633135d0523"
CACHE = Path("cache") / MD5


def fetch(url, **kw):
    session = requests.Session()
    session.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504]
            )
        ),
    )
    r = session.get(url, timeout=45, **kw)
    r.raise_for_status()
    return r


def part(bounds):
    start, stop = bounds
    path = CACHE / f"{start}-{stop}"
    if path.exists() and path.stat().st_size == stop - start:
        return start, path.read_bytes()
    interval = f"{start}-{stop-1}"
    with fetch(
        URL,
        headers={"Range": "bytes=" + interval, "Accept-Encoding": "identity"},
        stream=True,
    ) as r:
        if (
            r.status_code != 206
            or r.headers.get("Content-Range") != f"bytes {interval}/{SIZE}"
            or (
                SIZE == 294696732
                and "69e598ab-1190b71c" not in r.headers.get("ETag", "")
            )
        ):
            raise ValueError("Unknown edition or HTTP Range unavailable")
        data = r.content
    if len(data) != stop - start:
        raise IOError("Incomplete range")
    with tempfile.NamedTemporaryFile(dir=CACHE, delete=False) as tmp:
        tmp.write(data)
    os.replace(tmp.name, path)
    print("Downloaded", len(data), interval, flush=True)
    return start, data


def extract(leaves):
    CACHE.mkdir(parents=True, exist_ok=True)
    # This volume has a classic xref, a flat page tree and contiguous image objects.
    with ThreadPoolExecutor(4) as pool, tempfile.TemporaryDirectory() as td:
        path = Path(td) / "volume.pdf"
        with path.open("wb") as f:
            for pos, data in pool.map(part, [(0, 131072), (SIZE - 262144, SIZE)]):
                f.seek(pos)
                f.write(data)
        offset = int(re.search(rb"startxref\s+(\d+)", data)[1])
        rows = data[offset - pos :].splitlines()
        if rows[0] != b"xref" or not rows[1].startswith(b"0 "):
            raise ValueError("Unexpected PDF index")
        offsets = [int(row[:10]) for row in rows[2 : 2 + int(rows[1].split()[1])]]

        def add(ranges):
            with path.open("r+b") as f:
                for start, chunk in pool.map(part, ranges):
                    f.seek(start)
                    f.write(chunk)

        head = part((0, 131072))[1]
        kids = re.findall(rb"(\d+) 0 R", head.split(b"/Kids [")[1].split(b"]")[0])
        pages = [int(kids[i]) for i in leaves]
        add([(offsets[n], offsets[n + 2]) for n in pages])
        groups = []
        with path.open("rb") as f:
            for n in pages:
                f.seek(offsets[n])
                obj = f.read(offsets[n + 1] - offsets[n])
                first = int(re.search(rb"/fzImg0 (\d+) 0 R", obj)[1])
                last = max(map(int, re.findall(rb"(\d+) 0 R", obj)))
                groups.append((first, last))
        add([(offsets[a], offsets[b + 1]) for a, b in groups])
        with path.open("rb") as f:
            for i, n, (first, last) in zip(leaves, pages, groups):
                # Preserve original content streams, fonts, masks and images.
                buf = bytearray(b"%PDF-1.5\n")
                index = {}
                for oid in [1, 2, 3, 4, 5, 6, 7, 8, n, n + 1, *range(first, last + 1)]:
                    index[oid] = len(buf)
                    if oid == 1:
                        buf.extend(
                            b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
                        )
                    elif oid == 2:
                        buf.extend(
                            f"2 0 obj << /Type /Pages /Count 1 /Kids [{n} 0 R] >> endobj\n".encode()
                        )
                    else:
                        f.seek(offsets[oid])
                        buf.extend(f.read(offsets[oid + 1] - offsets[oid]))
                at = len(buf)
                buf.extend(f"xref\n0 {last+1}\n0000000000 65535 f \n".encode())
                for oid in range(1, last + 1):
                    buf.extend(
                        f"{index[oid]:010} 00000 n \n".encode()
                        if oid in index
                        else b"0000000000 00000 f \n"
                    )
                buf.extend(
                    f"trailer\n<< /Size {last+1} /Root 1 0 R >>\nstartxref\n{at}\n%%EOF\n".encode()
                )
                with fitz.open(stream=bytes(buf), filetype="pdf") as doc:
                    if doc.is_repaired or not doc[0].get_images():
                        raise ValueError("Invalid page")
                    doc.save(CACHE / f"{i}.pdf", garbage=3)


def render(i):
    with fitz.open(CACHE / f"{i}.pdf") as d:
        p = d[0]
        w, h = p.get_images()[0][2:4]
        pix = p.get_pixmap(matrix=fitz.Matrix(w / p.rect.width, h / p.rect.height))
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def configure(info):
    global CACHE, URL, SIZE, MD5
    MD5 = info["md5"]
    CACHE = Path("cache") / MD5
    CACHE.mkdir(parents=True, exist_ok=True)
    SIZE = int(info["size"])
    URL = "https://archive.org/download/Talmud_Bavli_Vilna_images/" + info["name"]
