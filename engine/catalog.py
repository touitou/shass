from pathlib import Path
import json, re

books = {}
for row in """1 Berakhot ברכות
2 Shabbat שבת
3 Eruvin עירובין
4 Pesachim פסחים
4 Beitzah ביצה
5 Rosh Hashanah ראש השנה
5 Yoma יומא
5 Sukkah סוכה
6 Megillah מגילה
6 Moed Katan מועד קטן
6 Chagigah חגיגה
6 Taanit תענית
7 Yevamot יבמות
8 Ketubot כתובות
9 Nedarim נדרים
9 Nazir נזיר
10 Gittin גיטין
11 Kiddushin קידושין
11 Sotah סוטה
12 Bava Kamma בבא קמא
13 Bava Metzia בבא מציעא
14 Bava Batra בבא בתרא
15 Sanhedrin סנהדרין
15 Shevuot שבועות
16 Avodah Zarah עבודה זרה
16 Horayot הוריות
16 Makkot מכות
17 Zevachim זבחים
17 Menachot מנחות
18 Chullin חולין
19 Bekhorot בכורות
19 Arakhin ערכין
19 Temurah תמורה
19 Keritot כריתות
19 Meilah מעילה
19 Tamid תמיד
20 Niddah נידה""".splitlines():
    vol, en, he = re.fullmatch(r"(\d+) ([a-zA-Z ]+) ([א-ת ]+)", row).groups()
    books[en.lower()] = books[he] = (int(vol), en)


def parse(q):
    name, num = q.lower().rsplit(" ", 1)
    volume, book = books[name]
    m = re.fullmatch(r"([0-9]{1,3}|[א-ת״׳]+)([ab.:]?)", num)
    if not m:
        raise ValueError("Invalid daf")
    val, side = m.groups()
    gem = dict(
        zip(
            "אבגדהוזחטיכלמנסעפצקרשת",
            [*range(1, 10), *range(10, 100, 10), 100, 200, 300, 400],
        )
    )
    n = int(val) if val.isdecimal() else sum(gem.get(c, 0) for c in val)
    if not 2 <= n <= 176:
        raise ValueError("Out of range")
    return volume, book, n, {".": "a", ":": "b", "": "ab"}.get(side, side)


def volume_info(volume):
    return json.loads(Path(__file__).with_name("volumes.json").read_text())[str(volume)]
