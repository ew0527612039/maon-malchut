# Rebuilds the city pages from the daycare system's current content (branches, "why", FAQ).
# Update CONTENT from the admin data, then run: python3 _src/sync_cities.py
import re, os, html, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = html.escape
HOURS = "א׳–ה׳: 7:30 עד 16:00 · ו׳: 7:30 עד 12:00"
BRANCHES = [  # מתוך ניהול המעון (תוכן האתר › הסניפים)
    {"city": "afula", "name": "מלכות עפולה", "address": "יצחק שמיר 24, עפולה", "open": False},
    {"city": "achisamach", "name": "מלכות אחיסמך פעוטות בוגרים", "address": "שבט זבולון 19, אחיסמך", "open": True},
    {"city": "achisamach", "name": "מלכות אחיסמך פעוטות", "address": "רחוב הרב עובדיה 11, אחיסמך", "open": True},
    {"city": "modiin-illit", "name": "מלכות מודיעין עילית", "address": "קצות החושן 8, מודיעין עילית", "open": False},
]
WHY = [("אחת לכל חמישה", "מטפלת קבועה שמכירה כל ילד בשמו, בהרגלים שלו ובחיוך שלו."),
       ("ברוח התורה", "ברכות, שירים ופרשת השבוע, בגובה העיניים של הקטנטנים."),
       ("אוכל ביתי", "מבושל במקום בכל יום, בכשרות מהדרין."),
       ("בטיחות בכל פינה", "כניסה מבוקרת, ריהוט מותאם לגיל וציוד בתקן."),
       ("חוגים והעשרה", "ריתמיקה, חי גן, תנועה ויצירה במהלך השבוע."),
       ("קשר יומיומי עם ההורים", "עדכונים שוטפים ואזור הורים אישי באתר.")]
FAQ = [("מאיזה גיל מקבלים?", "מגיל 3 חודשים ועד 3 שנים."),
       ("מה שעות הפעילות?", "ימים א׳–ה׳ 7:30–16:00. יום ו׳ 7:30–12:00."),
       ("כמה זה עולה?", "התשלום ייקבע בהתאם לדרגה של משרד העבודה."),
       ("איך נראית ההסתגלות?", "שבוע ראשון בשעות מקוצרות, בתיאום אישי."),
       ("מה קורה אחרי ההרשמה?", "אישור נשלח במייל. אחרי אישור הקבלה יישלח גם תקנון המעון.")]
CITY = {"achisamach": ("אחיסמך", "באחיסמך"), "afula": ("עפולה", "בעפולה"), "modiin-illit": ("מודיעין עילית", "במודיעין עילית")}
OPEN_CITIES = sorted({b["city"] for b in BRANCHES if b["open"]})

def card(b):
    tag = '<span class="tag open">ההרשמה פתוחה</span>' if b["open"] else '<span class="tag">הסניף אינו פעיל כרגע</span>'
    q = b["address"]
    return (f'<div class="card br"><b>מעון {e(b["name"])}</b><span>{e(b["address"])}</span><span class="muted">{HOURS}</span>{tag}'
            f'<a href="https://www.google.com/maps/search/?api=1&amp;query={e(q)}" rel="noopener">איך מגיעים במפה</a></div>')

for slug, (name, inn) in CITY.items():
    p = os.path.join(ROOT, slug + ".html"); s = open(p, encoding="utf-8").read()
    mine = [b for b in BRANCHES if b["city"] == slug]; is_open = any(b["open"] for b in mine)
    # branches
    s = re.sub(r'(<section class="alt"><div class="wrap"><h2>)(?:הסניף|הסניפים)[^<]*(</h2><div class="grid3">).*?(</div></div></section>)',
               lambda m: m.group(1) + ("הסניפים" if len(mine) > 1 else "הסניף") + " " + inn + m.group(2) + "".join(card(b) for b in mine) + m.group(3), s, count=1, flags=re.S)
    # lead
    if slug == "achisamach":
        lead = "באחיסמך פועלים שני בתים של מעון מלכות: בית לפעוטות ברחוב הרב עובדיה 11, ובית לפעוטות בוגרים ברחוב שבט זבולון 19. כך כל ילד נמצא עם בני גילו, בקצב ובמשחקים שמתאימים לו."
    elif not is_open:
        others = " ו".join("סניפי " + CITY[c][0] if c == "achisamach" else CITY[c][0] for c in OPEN_CITIES)
        lead = f"סניף מעון מלכות {inn} אינו פעיל כרגע. ההרשמה לשנה הבאה פתוחה ב{others} – אותו צוות, אותה אווירה ואותו יחס אישי."
    else:
        lead = None
    if lead:
        s = re.sub(r'<p class="lead">.*?</p>', f'<p class="lead">{e(lead)}</p>', s, count=1, flags=re.S)
    if not is_open:
        s = re.sub(r'<div class="ctas">.*?</div>', '<div class="ctas">' + "".join(f'<a class="btn btn-pink" href="/{c}">למעון {e(CITY[c][1])}</a>' for c in OPEN_CITIES) + '<a class="btn btn-line" href="/">לאתר המלא</a></div>', s, count=1, flags=re.S)
        if 'name="robots"' not in s:
            s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,follow">', 1)
    else:
        s = s.replace('<meta name="robots" content="noindex,follow">', '')
    # why
    s = re.sub(r'(<h2>למה הורים[^<]*</h2><div class="grid3">\s*).*?(</div></div></section>)',
               lambda m: m.group(1) + "".join(f'<div class="card v{i}"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for i, (t, d) in enumerate(WHY)) + m.group(2), s, count=1, flags=re.S)
    # faq (visible + schema)
    s = re.sub(r'(<h2>שאלות נפוצות</h2>).*?(</div></section>)', lambda m: m.group(1) + "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ) + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'\{"@type": ?"FAQPage".*?\]\}', json.dumps({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False), s, count=1, flags=re.S)
    s = s.replace("בתיאום אישי איתכם", "בתיאום אישי")
    open(p, "w", encoding="utf-8").write(s)
    print(slug, "open" if is_open else "closed")

# sitemap: only cities with an open branch
sm = os.path.join(ROOT, "sitemap.xml"); x = open(sm, encoding="utf-8").read()
for slug in CITY:
    if slug not in OPEN_CITIES:
        x = re.sub(r'\s*<url><loc>[^<]*/' + slug + r'</loc>.*?</url>', '', x, flags=re.S)
open(sm, "w", encoding="utf-8").write(x)
