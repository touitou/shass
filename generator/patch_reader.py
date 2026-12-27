#!/usr/bin/env python3
"""Ajoute un daf à reader.js du repo touitou/shass (titres, pages
autorisées, menu). Idempotent. Titres hébreux des masekhtot usuelles."""
import argparse, re
from pathlib import Path

HEBREW = {"Temurah":"תמורה","Kiddushin":"קידושין","Nazir":"נזיר",
 "Arakhin":"ערכין","Berakhot":"ברכות","Shabbat":"שבת","Eruvin":"עירובין",
 "Pesachim":"פסחים","Yoma":"יומא","Sukkah":"סוכה","Beitzah":"ביצה",
 "Rosh Hashanah":"ראש השנה","Taanit":"תענית","Megillah":"מגילה",
 "Moed Katan":"מועד קטן","Chagigah":"חגיגה","Yevamot":"יבמות",
 "Ketubot":"כתובות","Nedarim":"נדרים","Sotah":"סוטה","Gittin":"גיטין",
 "Bava Kamma":"בבא קמא","Bava Metzia":"בבא מציעא","Bava Batra":"בבא בתרא",
 "Sanhedrin":"סנהדרין","Makkot":"מכות","Shevuot":"שבועות",
 "Avodah Zarah":"עבודה זרה","Horayot":"הוריות","Zevachim":"זבחים",
 "Menachot":"מנחות","Chullin":"חולין","Bekhorot":"בכורות","Meilah":"מעילה",
 "Tamid":"תמיד","Niddah":"נידה"}
UNITS = "אבגדהוזחט"; TENS = "יכלמנסעפצ"

def hebrew_num(n):
    if n == 15: return "טו"
    if n == 16: return "טז"
    s = ""
    while n >= 100: s += "ק"; n -= 100
    if n >= 10: s += TENS[n // 10 - 1]; n %= 10
    if n: s += UNITS[n - 1]
    return s

def patch(path, book, daf, sides):
    src = Path(path).read_text(encoding="utf-8")
    key = f"{book}.{daf}"
    if f'"{key}"' not in src:
        title = f"{HEBREW.get(book, book)} {hebrew_num(daf)}"
        src = src.replace("const titles={",
                          f'const titles={{"{key}": "{title}", ', 1)
    for side in sides:
        page = f"{key}{side}"
        if f'"{page}"' not in src:
            src = re.sub(r'if\(!\[', f'if(!["{page}", ', src, count=1)
        if f'["{key}", "{side}"]' not in src:
            src = src.replace("for(const [id,part] of [[",
                              f'for(const [id,part] of [["{key}", "{side}"], [', 1)
    Path(path).write_text(src, encoding="utf-8")
    print("reader.js:", key, sides)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("reader"); ap.add_argument("book")
    ap.add_argument("daf", type=int); ap.add_argument("--sides", default="ab")
    a = ap.parse_args()
    patch(a.reader, a.book, a.daf, a.sides)
