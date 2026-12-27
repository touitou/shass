#!/usr/bin/env python3
"""Calcule les dafim du jour (heure de Montréal) et génère ceux qui
manquent dans le repo. Ancres de Jonathan :
- Daf Yomi : Temurah 7 le 27 déc. 2026, +1 par jour (les deux amudim).
  Fin de masekhet : passer à la suivante de la liste ci-dessous.
- Oraysa Kiddushin : 22a le dimanche 27 déc. 2026, un amud dim.–jeu.
- Daf a Week Nazir : 24 le dimanche 27 déc. 2026, +1 chaque dimanche.
"""
import argparse, datetime, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

# Ordre du Shass et nombre de dafim (dernier daf) par masekhet, pour
# enchaîner le Daf Yomi après Temurah.
ORDER = [("Temurah", 34), ("Keritot", 28), ("Meilah", 22), ("Tamid", 33),
         ("Niddah", 73)]

def daf_yomi(today):
    start = datetime.date(2026, 12, 27)
    offset = (today - start).days
    book, daf = "Temurah", 7 + offset
    for name, last in ORDER:
        if book == name and daf > last:
            daf -= last - 1  # le daf suivant est le 2 de la masekhet suivante
            idx = ORDER.index((name, last))
            if idx + 1 >= len(ORDER):
                raise SystemExit("Fin de liste Daf Yomi : mettre à jour ORDER")
            book = ORDER[idx + 1][0]
    return book, daf, "ab"

def oraysa(today):
    # 22a le dim. 27 déc. 2026 ; un amud par jour dim.–jeu.
    start = datetime.date(2026, 12, 27)
    days, d = 0, start
    while d < today:
        d += datetime.timedelta(days=1)
        if d.weekday() in (6, 0, 1, 2, 3):  # dim..jeu
            days += 1
    total = 22 * 2 + days  # en demi-dafim depuis 0a ; 22a = 44
    daf, side = total // 2, "ab"[total % 2]
    return "Kiddushin", daf, side

def daf_a_week(today):
    start = datetime.date(2026, 12, 27)
    weeks = (today - start).days // 7
    return "Nazir", 24 + weeks, "ab"

def todays(today):
    jobs = [daf_yomi(today), daf_a_week(today)]
    if today.weekday() in (6, 0, 1, 2, 3):
        jobs.append(oraysa(today))
    return jobs

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--date")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    today = (datetime.date.fromisoformat(a.date) if a.date
             else datetime.datetime.now(ZoneInfo("America/Toronto")).date())
    repo = Path(a.repo).resolve()
    for book, daf, sides in todays(today):
        stem = f"{book.lower()}{daf}"
        missing = [s for s in sides if not (repo / f"{stem}{s}.webp").exists()]
        print(today, book, daf, sides, "à générer:", missing or "rien")
        if a.dry_run or not missing:
            continue
        subprocess.run([sys.executable, "generate_daf.py", book, str(daf),
                        "--sides", "".join(missing), "--out", str(repo)],
                       check=True, cwd=Path(__file__).parent)
        subprocess.run([sys.executable, "patch_reader.py",
                        str(repo / "reader.js"), book, str(daf),
                        "--sides", "".join(missing)],
                       check=True, cwd=Path(__file__).parent)
