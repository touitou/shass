#!/usr/bin/env python3
"""Génère image + cartographie d'un daf au format du site touitou/shass.

Source : page SSR de talmud.dev (mots positionnés, segments Guemara,
pièces Rachi/Tosfot avec piece-key) rendue localement avec son CSS et
ses polices Mekorot, capture Playwright à 5x, boîtes de mots extraites
du DOM. Aucune IA, aucun OCR : les correspondances sont explicites.
Contrôle croisé avec l'API talmud.dev /api/daf (score de similarité).
"""
import argparse, json, re, sys, unicodedata
from pathlib import Path
from urllib.request import Request, urlopen

BASE = "https://talmud.dev"
CACHE = Path(__file__).parent / ".cache"

def fetch(url, binary=False):
    req = Request(url, headers={"User-Agent": "shass-generator/1.0"})
    with urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")

def cached(name, url, binary=False):
    CACHE.mkdir(exist_ok=True)
    p = CACHE / name
    if not p.exists():
        data = fetch(url, binary=True)
        p.write_bytes(data)
    return p.read_bytes() if binary else p.read_text("utf-8", "replace")

def normalize(s):
    s = unicodedata.normalize("NFKD", s)
    s = re.sub(r"[\u0591-\u05c7]", "", s)          # nikud / te'amim
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[^\u05d0-\u05ea ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def similarity(a, b):
    from difflib import SequenceMatcher
    a, b = normalize(a), normalize(b)
    if not a or not b:
        return 0.0
    return round(100 * SequenceMatcher(None, a, b).ratio(), 1)

def extract_root(html):
    m = re.search(r'<div class="daf-root[^"]*"[^>]*>', html)
    if not m:
        raise ValueError("daf-root introuvable dans la page talmud.dev")
    start, depth, i = m.start(), 0, m.start()
    for tag in re.finditer(r"<(/?)div\b[^>]*?(/?)>", html[start:]):
        if tag.group(2):
            continue
        depth += -1 if tag.group(1) else 1
        if depth == 0:
            return html[start:start + tag.end()]
    raise ValueError("daf-root non fermé")

def render_page(book, daf, side, outdir):
    page = f"{daf}{side}"
    html = fetch(f"{BASE}/daf/{book}/{page}?lang=fr")
    css_href = re.search(r'href="(/assets/[^"]+\.css)"', html).group(1)
    css = cached("talmud.css", BASE + css_href)
    for font in sorted(set(re.findall(r"url\(/fonts/([^)]+)\)", css))):
        cached(font, f"{BASE}/fonts/{font}", binary=True)
    css = css.replace("url(/fonts/", "url(.cache/")
    root = extract_root(html)
    work = Path(__file__).parent
    # « Blancs bizarres » (27 déc 2026) : les <br class=daf-pl> de
    # talmud.dev pré-découpent les lignes pour une autre largeur et la
    # justification étire chaque ligne avec d'énormes blancs entre
    # mots, Guemara comprise. Jonathan veut justifié des deux côtés
    # comme un daf Vilna, écartement minimal (l'aligné à droite a été
    # refusé). On retire ces <br>, le texte reflue, et la justification
    # se fait en inter-caractères : le mou de chaque ligne se répartit
    # entre les lettres au lieu d'écarter les mots, comme la
    # composition Vilna. Mesuré sur Temurah 8b : écarts entre mots
    # médians Guemara 2,3 px, Rachi 0,2, Tosfot 0,3, max 3,0, contre
    # 3,3/0,8/1,8 médians et max 6,5/7,1/5,6 en justifié classique.
    # Pas de word-spacing ajouté : dès 0,02em le texte déborde la
    # géométrie précalculée et les couches se chevauchent en bas.
    # et les variantes police réduite ou page élargie cassent la
    # géométrie précalculée des colonnes (blancs en bas de page).
    # Les boîtes sont mesurées après coup dans le DOM, donc la
    # cartographie suit exactement le nouveau rendu.
    root = re.sub(r'<br class="daf-pl">', ' ', root)
    # Police/interligne comme les pages existantes du site (Temurah 7,
    # mesuré 27 déc 2026 sur temurah7.json/webp : Guemara interligne
    # 17 px, hauteur de mot 17, Rachi/Tosfot interligne 14 px, mot 13,
    # largeur 552 px ; talmud.dev sert 14/14,72 et 9,52/12,89).
    # On monte les variables de police et d'interligne aux valeurs du
    # site et on étire la géométrie verticale précalculée du même
    # ordre (le texte prend plus de lignes), sinon les couches se
    # chevauchent. Largeur et colonnes inchangées.
    # Jonathan, 27 déc : sur la capture comparative, Temurah 7 paraît
    # plus espacé entre les lignes que le 8 généré. Mesure sur l'encre
    # des images (autocorrélation du profil de lignes) : pas de ligne
    # déjà identique, Guemara 17 px et côtés 14 px des deux côtés,
    # mais hauteur d'encre latérale médiane ~12,8-13,6 px générée
    # contre ~11,8-13,2 px sur Temurah 7, donc blanc interligne plus
    # petit. Interligne latéral monté à 15 px pour retrouver le même
    # blanc visible, géométrie verticale étirée en proportion
    # (x1,45 au lieu de x1,35) pour éviter tout chevauchement en bas.
    def _scale_root(m):
        style = m.group(0)
        # Jonathan, 27 déc : police plus grasse/grande sur le 8 que
        # sur le 7, encore trop serré. Mesure encre : côtés 13,6 px
        # CSS de hauteur contre 11,5-12,5 sur Temurah 7b. Tailles
        # redescendues Guemara 16->15, côtés 10,34->9,6, interlignes
        # inchangés ; encre latérale 12,6 px après, trait plus fin.
        repl = {"--daf-font-size-main": "15px",
                "--daf-line-height-main": "17px",
                "--daf-font-size-side": "9.6px",
                "--daf-line-height-side": "15px"}
        for k, v in repl.items():
            style = re.sub(re.escape(k) + r": [0-9.]+px", f"{k}: {v}", style)
        for k in ("--daf-start", "--daf-inner", "--daf-outer",
                  "--daf-main-inner",
                  "--daf-main-outer", "--daf-inner-end",
                  "--daf-outer-end"):
            style = re.sub(re.escape(k) + r": ([0-9.]+)px",
                           lambda mm: f"{k}: {float(mm.group(1)) * 1.45:.2f}px",
                           style)
        # Première ligne de Guemara : sur les pages du site (Temurah 7
        # mesuré 27 déc 2026), elle commence à 85,7 px du haut de
        # l'image (padding 16 inclus), presque toujours. Étirer
        # --daf-main-start x1,45 la descendait à 106,5 px sur
        # Temurah 8b, Jonathan l'a signalé. On le fixe à 69,86 px,
        # ce qui replace la première ligne à 85,7 px ; le bloc
        # supérieur des mefarchim fait environ 5 lignes latérales.
        style = re.sub(r"--daf-main-start: [0-9.]+px",
                       "--daf-main-start: 69.86px", style)
        style = re.sub(r"height: ([0-9.]+)px",
                       lambda mm: f"height: {float(mm.group(1)) * 1.45:.2f}px",
                       style, count=1)
        return style
    root = re.sub(r'style="[^"]*"', _scale_root, root, count=1)
    compact = (".daf-root.daf-printed .daf-text"
               "{text-align:justify;text-align-last:right}"
               ".daf-root.daf-printed .daf-main .daf-text,"
               ".daf-root.daf-printed .daf-inner .daf-text,"
               ".daf-root.daf-printed .daf-outer .daf-text"
               "{text-justify:inter-character}")
    doc = ("<!doctype html><html><head><meta charset=utf-8><style>"
           "body{margin:0;background:#f8f5ee}#page{padding:16px;background:#f8f5ee;width:fit-content}" + css + compact +
           "</style></head><body><div id=page>" + root + "</div></body></html>")
    tmp = work / ".render.html"
    tmp.write_text(doc, encoding="utf-8")

    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--no-sandbox"])
        p = b.new_page(viewport={"width": 700, "height": 1600},
                       device_scale_factor=5)
        p.goto(tmp.as_uri())
        p.evaluate("async () => { await document.fonts.ready; }")
        p.wait_for_timeout(300)
        # La hauteur précalculée par talmud.dev peut être plus courte que
        # le texte réel (Temurah 8b : Rachi débordait de ~25 px et était
        # coupé en bas). Étendre la page jusqu'au dernier mot avant de
        # mesurer, pour ne rien perdre.
        p.evaluate("""() => {
          const page = document.querySelector('#page');
          const R = page.getBoundingClientRect();
          let bottom = R.bottom;
          for (const w of document.querySelectorAll('.daf-word'))
            bottom = Math.max(bottom, w.getBoundingClientRect().bottom);
          if (bottom > R.bottom) page.style.height = (bottom - R.top + 16) + 'px';
        }""")
        data = p.evaluate("""() => {
          const root = document.querySelector('#page');
          const R = root.getBoundingClientRect();
          const words = [];
          for (const w of document.querySelectorAll('.daf-word')) {
            const r = w.getBoundingClientRect();
            const piece = w.closest('.daf-comm-piece');
            words.push({
              text: w.textContent,
              seg: w.dataset.seg ?? null,
              comm: piece ? piece.dataset.comm : null,
              pieceKey: piece ? piece.dataset.pieceKey : null,
              line: w.dataset.line,
              x: (r.x - R.x) / R.width, y: (r.y - R.y) / R.height,
              w: r.width / R.width, h: r.height / R.height,
            });
          }
          return {width: Math.round(R.width), height: Math.round(R.height), words};
        }""")
        shot = outdir / f"{book.lower()}{daf}{side}.png"
        p.locator("#page").screenshot(path=str(shot))
        b.close()
    return data, shot

def lines_of(words):
    """Regroupe les mots en rectangles par ligne visuelle (même y, contigus)."""
    rows = {}
    for w in words:
        key = round(w["y"], 3)
        rows.setdefault(key, []).append(w)
    lines = []
    for y in sorted(rows):
        ws = sorted(rows[y], key=lambda w: w["x"])
        x0 = min(w["x"] for w in ws); x1 = max(w["x"] + w["w"] for w in ws)
        h = max(w["h"] for w in ws)
        lines.append([round(x0, 7), round(y, 7), round(x1 - x0, 7), round(h, 7)])
    return lines

def build_items(book, daf, side, data):
    api = json.loads(fetch(f"{BASE}/api/daf/{book}/{daf}{side}"))
    items, report = [], {"segments": 0, "rashi": 0, "tosafot": 0, "doubtful": []}
    segs = {}
    for w in data["words"]:
        if w["seg"] is not None:
            segs.setdefault(int(w["seg"]), []).append(w)
    for seg in sorted(segs):
        ws = segs[seg]
        ref_text = api["mainSegmentsHe"][seg] if seg < len(api["mainSegmentsHe"]) else ""
        sim = similarity(" ".join(w["text"] for w in ws), ref_text)
        items.append({"id": f"g{side}{seg+1}", "anchor": f"{side}{seg+1}",
                      "ref": f"{book} {daf}{side}:{seg+1}",
                      "lines": lines_of(ws), "similarity": sim})
        report["segments"] += 1
        if sim < 85: report["doubtful"].append(items[-1]["ref"] + f" sim={sim}")
    for comm, prefix, label in (("rashi", "r", "Rashi"), ("tosafot", "t", "Tosafot")):
        pieces = {}
        for w in data["words"]:
            if w["comm"] == comm and w["pieceKey"]:
                pieces.setdefault(w["pieceKey"], []).append(w)
        api_pieces = dict(zip(api[comm]["pieceKeys"], api[comm]["pieces"]))
        for key in sorted(pieces, key=lambda k: [int(x) for x in k.split(":")]):
            seg, num = key.split(":")
            ws = pieces[key]
            sim = similarity(" ".join(w["text"] for w in ws), api_pieces.get(key, ""))
            items.append({"id": f"{prefix}{side}{seg}:{num}",
                          "anchor": f"{side}{seg}",
                          "ref": f"{label} on {book} {daf}{side}:{seg}:{num}",
                          "lines": lines_of(ws), "similarity": sim})
            report[comm] += 1
            if sim < 85: report["doubtful"].append(items[-1]["ref"] + f" sim={sim}")
    return items, report

def generate(book, daf, sides, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    mapping, reports = {}, {}
    for side in sides:
        data, shot = render_page(book, daf, side, outdir)
        items, report = build_items(book, daf, side, data)
        mapping[side] = {"width": data["width"], "height": data["height"],
                         "items": items}
        reports[side] = report
        # PNG -> WebP comme le site (2760 px de large à 5x)
        from PIL import Image
        im = Image.open(shot).convert("RGB")
        webp = outdir / f"{book.lower()}{daf}{side}.webp"
        im.save(webp, "WEBP", quality=94)
        shot.unlink()
        print(book, f"{daf}{side}", im.size, report)
    target = outdir / f"{book.lower()}{daf}.json"
    if target.exists():  # fusion : ne pas perdre l'autre amud déjà généré
        old = json.loads(target.read_text(encoding="utf-8"))
        old.update(mapping); mapping = old
    target.write_text(json.dumps(mapping, ensure_ascii=False), encoding="utf-8")
    return reports

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("book"); ap.add_argument("daf", type=int)
    ap.add_argument("--sides", default="ab")
    ap.add_argument("--out", default="output")
    a = ap.parse_args()
    generate(a.book, a.daf, a.sides, Path(a.out))
