#!/usr/bin/env python3
"""Build the Tashkent Expat Listings pages (art, music, theatre & film, dance, sport).

Rules (see METHOD.md): English or language-independent events only; only events within
WINDOW_DAYS of RUN_DATE; only events with tickets on sale or a published entry price (free counts);
neutral, factual descriptions."""
import datetime as dt
import html
import json
import os
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
RUN_DATE = "2026-12-07"   # set to the date of each refresh
WINDOW_DAYS = 30
TODAY = dt.date.fromisoformat(RUN_DATE)
WINDOW_END = TODAY + dt.timedelta(days=WINDOW_DAYS)

# iTicket images (API v6, from Nov 2026): horizontal_card_url (800x448); cover_url when the card is the generic placeholder.
IT = "https://cdn.iticket.uz/event/horizontal_card/"
ITC = "https://cdn.iticket.uz/event/cover/"
AF = "https://www.afisha.uz/uploads/media/"
class _SG(str):
    """ShowGo originals can be 5000px+; serve them through ShowGo's own 640px image optimiser."""
    def __add__(self, path):
        return "https://showgo.uz/_next/image?url=" + urllib.parse.quote("https://api.showgo.uz/storage/images/" + path, safe="") + "&w=640&q=75"


SG = _SG("")

# name, coords-or-query
V = {
    "navoi": ("Navoi Theatre (Bolshoi)", "41.309277,69.271248"),
    "humo": ("Humo Arena", "41.308170,69.2515825"),
    "palace": ("Palace of Friendship of Peoples", "41.3086,69.2417"),
    "turkiston": ("Turkiston Palace of Arts", "41.321520,69.269421"),
    "cons": ("State Conservatory of Uzbekistan", "41.314108,69.2550667"),
    "panorama": ("Panorama Cinema Palace", "41.319057,69.260254"),
    "unions": ("Palace of Trade Unions", "41.3088281,69.2769381"),
    "yunusobod": ("Yunusobod Sports Complex", "41.34654,69.28321"),
    "tcm": ("Tashkent City Mall, 2nd floor", "41.3161731,69.2498485"),
    "rusdrama": ("Russian Drama Theatre", "41.310288,69.2704618"),
    "operetta": ("Operetta Theatre (Musical Comedy)", "41.283403,69.208047"),
    "uzdrama": ("State Drama Theatre", "41.3252302,69.241066"),
    "youth": ("Theatre of Young Spectators", "41.3241787,69.254167"),
    "pakhtakor": ("Pakhtakor Central Stadium", "41.3154616,69.2602372"),
    "tplus": ("Theatre+ (ex-Zarafshan)", "41.312811,69.273405"),
    "ilkhom": ("Ilkhom Theatre", "Ilkhom Theatre, 5 Pakhtakor Street, Tashkent"),
    "cca": ("CCA Tashkent", "Centre for Contemporary Arts Tashkent"),
    "nbu": ("Gallery of Fine Arts of Uzbekistan (NBU)", "Gallery of Fine Arts of Uzbekistan, 2 Buyuk Turon, Tashkent"),
    "histmus": ("State Museum of History of Uzbekistan", "State Museum of History of Uzbekistan, Tashkent"),
    "goethe": ("Goethe-Institut Tashkent", "Goethe-Institut Tashkent"),
    "artepa": ("ARTepa Gallery, Green University", "Green University, Osiyo Street, Tashkent"),
    "library": ("Republican Children's Library", "Republican Children's Library, 47 Yahyo Gulomov Street, Tashkent"),
    "andakulova": ("Andakulova Gallery", "Andakulova Gallery, 7 Bobur Zokirov Street, Tashkent"),
    "tauz": ("TÁUZ art space", "TAUZ art space, Furkat Street, Tashkent"),
    "kinoxona": ("kinoxona art cinema", "17 Chimkent Street, Tashkent"),
    "sahna": ("Sahna Stand-Up Club", "17 Matbuotchilar Street, Tashkent"),
    "circus": ("State Circus of Uzbekistan", "Tashkent State Circus"),
    "cinematica": ("Cinematica, Tashkent City Mall (4th floor)", "41.3165,69.254"),
    "azimut": ("AZIMUT Grand Hotel Tashkent", "AZIMUT Grand Hotel Tashkent, 107A Amir Temur Avenue"),
    "artikul": ("Studio Artikul 32", "Artikul 32, 34 Bogibuston Street, Tashkent"),
    "ichkari": ("ICHKARI museum", "41.2884310,69.2419630"),
    "anhor": ("Start: 2 Ankhor Embankment (near Urda)", "41.319756,69.266945"),
    "lokostadium": ("Lokomotiv Stadium", "41.3612896,69.3952602"),
    "artuy": ("Artuy art gallery", "41.281097,69.251082"),
    "railway": ("Palace of Culture of Railway Workers", "41.2953476,69.2863988"),
    "regen": ("Regeneration Art Gallery", "41.3184860,69.2935710"),
    "alpomish": ("Alpomish Ice Palace", "41.3448360,69.2054350"),
    "holidayinn": ("Holiday Inn Tashkent City", "41.3147016,69.2441129"),
    "tbc": ("Tashkent (venue TBC)", None),
}


def maps(key):
    name, q = V[key]
    if not q:
        return None
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q, safe=",")


def d(s):
    return dt.date.fromisoformat(s)


def fmt_day(x):
    return f"{x.strftime('%a')} {x.day} {x.strftime('%b')}"


def when_text(item):
    """Build the date chip text."""
    if "opens" in item:   # film runs: "From …" before they open, "Until …" once they are showing
        if d(item["opens"]) >= TODAY:
            return f"From {fmt_day(d(item['opens']))}"
        return f"Until {fmt_day(run_end(item))}"
    if "until" in item:
        u = d(item["until"])
        y = f" {u.year}" if u.year != 2026 else ""
        return f"Until {fmt_day(u)}{y}"
    if "range" in item:
        a, b = d(item["range"][0]), d(item["range"][1])
        y = f" {b.year}" if b.year != 2026 else ""
        t = f" · {item['time']}" if item.get("time") else ""
        if a.month == b.month:
            return f"{a.strftime('%a')} {a.day} – {fmt_day(b)}{y}{t}"
        return f"{fmt_day(a)} – {fmt_day(b)}{y}{t}"
    if "dates" in item:
        ds = [d(x) for x in item["dates"]]
        if item.get("times"):   # different times on different days: {"2026-11-12": "19:30", ...}
            return "; ".join(f"{fmt_day(x)} · {item['times'].get(x.isoformat(), item.get('time', ''))}".rstrip(" ·")
                             for x in ds)
        t = f" · {item['time']}" if item.get("time") else ""
        if len(ds) == 1:
            return f"{fmt_day(ds[0])}{t}"
        if len(ds) == 2:
            if ds[0].month == ds[1].month:
                return f"{ds[0].strftime('%a')} {ds[0].day} & {fmt_day(ds[1])}{t}"
            return f"{fmt_day(ds[0])} & {fmt_day(ds[1])}{t}"
        return ", ".join(f"{x.strftime('%a')} {x.day}" for x in ds[:-1]) + f" & {fmt_day(ds[-1])}{t}"
    return item.get("when", "")


def sort_key(item):
    if "sort_override" in item:
        return item["sort_override"]
    if "until" in item:
        return item["until"]
    if "opens" in item:
        return item["opens"]
    if "range" in item:
        return item["range"][0]
    if "dates" in item:
        return item["dates"][0]
    return item.get("sort", "2026-11-01")


def money(lo, hi=None):
    if lo == 0 and not hi:
        return "Free"
    if hi and hi != lo:
        return f"{lo:,}–{hi:,} UZS"
    return f"From {lo:,} UZS" if hi is None else f"{lo:,} UZS"


def esc(s):
    return html.escape(s, quote=True)


CSS = """
.tel{--tel-ink:#1f2937;--tel-navy:#1e3a5f;--tel-gold:#b8860b;--tel-muted:#64748b;--tel-line:#e2e8f0;--tel-chip:#edf2f7;font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:var(--tel-ink);line-height:1.45;max-width:1080px;margin:0 auto;padding:8px}
.tel *{box-sizing:border-box}
.tel,.tel h2,.tel h3,.tel p{text-align:left;letter-spacing:normal;text-transform:none}
.tel h2,.tel h3{font-family:inherit;padding:0;border:0;background:none}
.tel-head{margin:0 0 12px}
.tel-head h2{font-size:1.45rem;color:var(--tel-navy);margin:0 0 2px}
.tel-tabs{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 16px;padding:0 0 12px;border-bottom:2px solid var(--tel-line)}
.tel-tab{background:var(--tel-chip);color:var(--tel-navy);border:0;padding:7px 13px;margin:0;border-radius:6px;font-family:inherit;font-size:.84rem;font-weight:600;line-height:1.2;text-transform:none;letter-spacing:normal;box-shadow:none;cursor:pointer}
.tel-tab:hover{background:#cbd5e1}
.tel-tab.on{background:var(--tel-navy);color:#fff}
.tel-tab span{opacity:.7;font-weight:500}
.tel-grid{display:grid;grid-template-columns:1fr;gap:16px}
@media(min-width:620px){.tel-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:960px){.tel-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
.tel-card{background:#fff;border:1px solid var(--tel-line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 1px 4px rgba(15,23,42,.06)}
.tel-card[hidden]{display:none}
.tel-img{position:relative;aspect-ratio:1.91/1;background:linear-gradient(135deg,#1e3a5f 0%,#2b4c7e 60%,#b8860b 160%);overflow:hidden}
.tel-img img{position:absolute!important;inset:0;width:100%!important;height:100%!important;max-width:none!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;object-fit:cover;display:block;box-shadow:none!important}
.tel-ph{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;color:#fff;text-align:center;padding:12px}
.tel-ph b{font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;opacity:.85}
.tel-ph i{font-style:normal;font-size:1.05rem;font-weight:700;line-height:1.25}
.tel-badges{position:absolute;top:8px;left:8px;right:8px;display:flex;flex-wrap:wrap;gap:4px;z-index:2}
.tel-badge{background:rgba(255,255,255,.94);color:var(--tel-navy);font-size:.68rem;font-weight:700;padding:2px 8px;border-radius:999px;box-shadow:0 1px 2px rgba(0,0,0,.15)}
.tel-badge.hot{background:#b91c1c;color:#fff}
.tel-badge.free{background:#15803d;color:#fff}
.tel-badge.new{background:var(--tel-gold);color:#fff}
.tel-badge.eng{background:#1d4ed8;color:#fff}
.tel-body{padding:14px 16px 14px;display:flex;flex-direction:column;flex:1}
.tel-title{font-size:1.04rem;line-height:1.3;margin:0 0 4px}
.tel-title a{color:var(--tel-navy);text-decoration:none}
.tel-title a:hover{color:var(--tel-gold);text-decoration:underline}
.tel-venue{font-size:.85rem;font-weight:600;color:var(--tel-gold)}
.tel-venue a{color:var(--tel-gold);text-decoration:none}
.tel-venue a:hover{text-decoration:underline}
.tel-when{align-self:flex-start;background:#f1f5f9;color:var(--tel-navy);font-size:.79rem;font-weight:600;padding:3px 8px;border-radius:4px;margin:8px 0}
.tel-desc{font-size:.86rem;color:#334155;margin:0 0 12px}
.tel-desc ul{margin:4px 0 0;padding-left:18px}
.tel-meta{font-size:.78rem;color:var(--tel-muted);margin:-6px 0 12px}
.tel-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:auto;padding-top:10px;border-top:1px solid var(--tel-line)}
.tel-price{font-size:.82rem;font-weight:600;color:var(--tel-ink)}
.tel-btn{display:inline-block;border:0;line-height:1.3;background:var(--tel-navy);color:#fff!important;text-decoration:none;padding:6px 12px;border-radius:4px;font-size:.79rem;font-weight:600;white-space:nowrap;transition:background .2s}
.tel-btn:hover{background:var(--tel-gold)}
.tel-empty{grid-column:1/-1;font-size:.9rem;color:var(--tel-muted);margin:4px 0}
""".strip()

JS = """(function(){var r=document.getElementById('%s');if(!r)return;var tabs=r.querySelectorAll('.tel-tab'),cards=r.querySelectorAll('.tel-card');for(var i=0;i<tabs.length;i++){tabs[i].addEventListener('click',function(){var t=this.getAttribute('data-f');for(var j=0;j<tabs.length;j++){tabs[j].classList.remove('on');tabs[j].setAttribute('aria-selected','false');}this.classList.add('on');this.setAttribute('aria-selected','true');for(var k=0;k<cards.length;k++){var c=cards[k].getAttribute('data-f')||'';cards[k].hidden=!(t==='all'||(' '+c+' ').indexOf(' '+t+' ')>-1);}});}})();"""


def card(it, label):
    badges = "".join(
        f'<span class="tel-badge {cls}">{esc(txt)}</span>' for txt, cls in it.get("badges", [])
    )
    pos = f' style="object-position:{it["pos"]}"' if it.get("pos") else ""
    img = ""
    if it.get("img"):
        img = (
            f'<img src="{esc(it["img"])}" alt="{esc(it["t"])}" loading="lazy" decoding="async" '
            f'referrerpolicy="no-referrer"{pos} onerror="this.remove()">'
        )
    ph_top = it.get("ph", label)
    vname = V[it["v"]][0] if it["v"] in V else it["v"]
    vlabel = it.get("vlabel", vname)
    m = maps(it["v"]) if it["v"] in V else None
    venue = (
        f'<a href="{esc(m)}" target="_blank" rel="noopener" title="Open in Google Maps">📍 {esc(vlabel)}</a>'
        if m
        else f"📍 {esc(vlabel)}"
    )
    meta = f'<div class="tel-meta">{esc(it["meta"])}</div>' if it.get("meta") else ""
    desc = it["d"] if it.get("raw") else esc(it["d"])
    return f"""<article class="tel-card" data-f="{esc(' '.join(it['f']))}">
<div class="tel-img"><div class="tel-ph"><b>{esc(ph_top)}</b><i>{esc(it['t'])}</i></div>{img}<div class="tel-badges">{badges}</div></div>
<div class="tel-body">
<h3 class="tel-title"><a href="{esc(it['u'])}" target="_blank" rel="noopener">{esc(it['t'])}</a></h3>
<div class="tel-venue">{venue}</div>
<div class="tel-when">{esc(when_text(it))}</div>
<p class="tel-desc">{desc}</p>{meta}
<div class="tel-foot"><span class="tel-price">{esc(it['p'])}</span><a class="tel-btn" href="{esc(it['u'])}" target="_blank" rel="noopener">{esc(it.get('btn','Tickets'))} ↗</a></div>
</div>
</article>"""



# ---------------------------------------------------------------- rules
NOT_ON_SALE = ("tba", "tbc", "soon", "not published", "ask at", "check with")


def run_end(it):
    """Last day of a film run: runs_to (Cinematica's date_end) if given, else a week from the opening day."""
    return d(it["runs_to"]) if it.get("runs_to") else d(it["opens"]) + dt.timedelta(days=6)


def in_window(it):
    """Trim an item to the 30-day window. Returns the item (possibly with fewer dates) or None.
    General rule: once listed, an item stays on until it has passed (last date, end of run, closing day)."""
    it = dict(it)
    if "until" in it:  # exhibitions: listed while open
        return it if d(it["until"]) >= TODAY and d(it.get("from", RUN_DATE)) <= WINDOW_END else None
    if "opens" in it:  # film runs: listed from before they open until the run ends
        return it if run_end(it) >= TODAY and d(it["opens"]) <= WINDOW_END else None
    if "range" in it:
        a, b = d(it["range"][0]), d(it["range"][1])
        return it if b >= TODAY and a <= WINDOW_END else None
    if "dates" in it:
        keep = [x for x in it["dates"] if TODAY <= d(x) <= WINDOW_END]
        if not keep:
            return None
        it["dates"] = keep
        return it
    raise ValueError(f"{it['t']}: no date")


def check(it):
    p = it["p"].lower()
    if any(w in p for w in NOT_ON_SALE):
        raise ValueError(f"{it['t']}: tickets not on sale / price not published ({it['p']})")
    if not it.get("u", "").startswith("https://"):
        raise ValueError(f"{it['t']}: missing link")


def title_range():
    y = f" {WINDOW_END.year}"
    return f"{TODAY.day} {TODAY.strftime('%b')} – {WINDOW_END.day} {WINDOW_END.strftime('%b')}{y}"


def build(key, name, label, tabs, items):
    cid = f"tel-{key}"
    for it in items:
        check(it)
    items = sorted(filter(None, (in_window(i) for i in items)), key=sort_key)
    counts = {f: sum(1 for i in items if f in i["f"]) for f, _ in tabs}
    tab_html = f'<button class="tel-tab on" data-f="all" role="tab" aria-selected="true">All <span>({len(items)})</span></button>'
    for f, tname in tabs:
        if counts[f]:
            tab_html += f'<button class="tel-tab" data-f="{f}" role="tab" aria-selected="false">{esc(tname)} <span>({counts[f]})</span></button>'
    cards = "\n".join(card(i, label) for i in items)
    if not items:   # nothing on sale in the window: a plain note instead of an empty grid and an "All (0)" tab
        tab_html = ""
        cards = '<p class="tel-empty">No events with tickets on sale for these dates yet.</p>'
    title = f"{name} · {title_range()}"
    tabs_div = f'<div class="tel-tabs" role="tablist">{tab_html}</div>\n' if tab_html else ""
    snippet = f"""<!-- Tashkent Expat Listings · {name} · updated {RUN_DATE} -->
<style>
{CSS}
</style>
<div class="tel" id="{cid}">
<div class="tel-head"><h2>{esc(title)}</h2></div>
{tabs_div}<div class="tel-grid">
{cards}
</div>
</div>
<script>{JS % cid}</script>
"""
    path = os.path.join(OUT, f"{key}.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(snippet)
    return path, snippet, items


# ---------------------------------------------------------------- ART (exhibitions: listed while open)
ART = [
    dict(t="ESKAPISMUSTAN — Nika Misyura (opening)", v="goethe", dates=["2026-12-07"], time="19:00",
         u="https://www.afisha.uz/ru/exhibitions/2026/12/02/eskapism", btn="Details (RU)",
         d="Opening of an exhibition of photographs, sculpture and painting by Nika Misyura, set between abstraction and reality, in the institute's basement exhibition space. The evening includes a talk with the artist and music, in Russian, English and German.",
         meta="After the opening the exhibition is open 10:00–18:00; no closing date has been announced yet.",
         p="Free", img=AF + "2026/12/a102bc08d92220349d7a83c4d0962bfd_m.webp",
         badges=[("Free", "free")], f=["free"]),
    dict(t="San'at Up", v="goethe", until="2026-12-12",
         u="https://www.afisha.uz/ru/exhibitions/2026/10/01/sanatup-gi", btn="Details (RU)",
         d="Works by young artists from Uzbekistan and Tajikistan selected through the San'at Up competition, displayed in the institute's stairwell.",
         meta="10:00–19:00.",
         p="Free", img=AF + "2026/09/1057ff60173b79351bfeccab600fafd4_m.webp",
         badges=[("Free", "free")], f=["closing", "free"]),
    dict(t="How Rivers Become Clouds — Rushana Alimova", v="ilkhom", vlabel="Ilkhom Theatre (exhibition space)",
         until="2026-12-13", **{"from": "2026-11-18"},
         u="https://www.afisha.uz/ru/exhibitions/2026/11/16/rivers-become-clouds", btn="Details (RU)",
         d="Paintings and installations by Rushana Alimova, some shown for the first time. The exhibition compares how people change through memory and life events with the water cycle.",
         meta="Tue–Sun 11:00–18:00 (closed Mondays).",
         p="Free", img=AF + "2026/11/9beaec4229fbbc3dff28f66cc95f91d5_m.webp",
         badges=[("Free", "free")], f=["closing", "free"]),
    dict(t="Interflows", v="artepa", until="2026-12-15",
         u="https://www.afisha.uz/ru/exhibitions/2026/09/28/interflows", btn="Details (RU)",
         d="Exhibition on water in Central Asia and its ecological, political and social dimensions, by the DAVRA research group and Art Station. Includes work by young artists from the region and Saodat Ismailova's film Stains of Oxus. The display changes during the run.",
         p="Free", img=AF + "2026/09/54a3063a884452f9b882db8ad30cca41_m.webp",
         badges=[("Free", "free")], f=["closing", "free"]),
    dict(t="Savitsky's Diaries: Old and New", v="tcm", until="2027-01-24",
         u="https://www.afisha.uz/ru/exhibitions/2026/10/22/savitskys-diaries", btn="Details (RU)",
         d="Multimedia exhibition combining painting, music, light and movement, about Igor Savitsky, founder of the Karakalpakstan State Museum of Art in Nukus. Organised by ACDF; curated by Aziza Izamova.",
         meta="Mon–Thu 10:00–23:00, Fri–Sun 10:00–00:00. 40,000 UZS Mon–Wed, 60,000 UZS Fri–Sun; free on Thursdays (no booking, first come first served). Children under 10 free. Afisha lists the exhibition until 24 January; iTicket has no dates on sale at the moment.",
         p="40,000–60,000 UZS (free on Thursdays)", img=AF + "2026/10/ed0d62684b290e628fcc2fedf3b39631_m.webp",
         badges=[("Multimedia", "")], f=["long"]),
    dict(t="NeUyat festival exhibition", v="ichkari", until="2026-12-12", **{"from": "2026-11-22"},
         u="https://www.afisha.uz/ru/exhibitions/2026/11/17/neuyat2026", btn="Details (RU)",
         d="Touring exhibition of the fifth NeUyat festival on hidden forms of violence, organised by the media project NeMolchi.uz. Twelve women artists from Uzbekistan and Karakalpakstan show painting, textiles, video and installations about women's experience, silence, shame, personal boundaries and whether home is always a safe place. After Nukus, Navoi and Samarkand, Tashkent is its fourth stop.",
         meta="Daily 11:00–20:00. It replaces the Yalt-Yult exhibition, which has closed.",
         p="Free", img=AF + "2026/11/a777b56d18986e7e477da4aadbe4ddf1_m.webp",
         badges=[("Free", "free")], f=["closing", "free"]),
    dict(t="Anvar Rakhmatullaev — 90th anniversary exhibition", v="nbu", until="2026-12-20", **{"from": "2026-11-25"},
         u="https://www.afisha.uz/ru/exhibitions/2026/11/24/rahmatul90", btn="Details (RU)",
         d="Exhibition marking 90 years since the birth of the sculptor Anvar Rakhmatullaev, People's Artist of Uzbekistan, who made many of the monuments and memorial complexes in Tashkent and the regions. It covers his monumental work and his smaller studio sculpture.",
         meta="Tue–Sat 10:00–17:00 (closed Sun and Mon).",
         p="10,000–50,000 UZS (gallery entry)", img=AF + "2026/11/69e94b55e1084825b87a76e34a06fa38_m.webp",
         f=["closing"]),
    dict(t="Hikmah", v="cca", until="2027-01-31",
         u="https://ccat.uz/en/programme/hikmah-exhibition", btn="Details",
         d="Opening exhibition of the Centre for Contemporary Arts Tashkent: new commissions and recent works by Uzbek and international artists on wisdom, spirit and the transformation of matter. The centre occupies a restored 1912 diesel power station.",
         meta="Tue–Thu and Sun 10:00–20:00, Fri–Sat 10:00–22:00; closed Mondays and on 8 December. Free, but visitors must register in advance on the CCA website.",
         p="Free", img=AF + "2026/08/8d19dc8eb2f5bc2b8c6e6ec1aa41ccb7_m.webp",
         badges=[("Free", "free")], f=["long", "free"]),
    dict(t="Between Sleep and Waking — Bakhrom Sabirov", v="andakulova", vlabel="Andakulova Gallery, Tashkent City Mall",
         until="2027-01-08", **{"from": "2026-12-08"},
         u="https://www.afisha.uz/ru/exhibitions/2026/12/02/sabirov-0812", btn="Details (RU)",
         d="Solo exhibition of painting and graphics by Bakhrom Sabirov, an Uzbek artist who has lived and worked in the Netherlands for more than 30 years. His work draws on Sufi philosophy, ancient Persia and Eastern art traditions, combining mythological figures with the look of miniature painting.",
         meta="Opens on 8 December at 18:00.",
         p="Free", img=AF + "2026/12/3fd19f8e0e26bf7f793a9ddf4137c799_m.webp",
         badges=[("Free", "free")], f=["long", "free"]),
    dict(t="Where It's Warm", v="tauz", until="2027-01-20", **{"from": "2026-12-02"},
         u="https://www.afisha.uz/ru/exhibitions/2026/12/01/gdeteplo", btn="Details (RU)",
         d="Group exhibition of Uzbek artists from several generations on home, the people close to us and the memories that keep us warm.",
         meta="Open 12:00–20:00.",
         p="Free", img=AF + "2026/11/47ca90c9d3bcb70a691d7eb25cabcf21_m.webp",
         badges=[("Free", "free")], f=["long", "free"]),
    dict(t="UWIQ — Bazarbay and Bakhtiyar Serekeev", v="regen", until="2027-01-08",
         u="https://www.afisha.uz/ru/exhibitions/2026/12/02/uwiq", btn="Details (RU)",
         d="Work by two generations of Karakalpak artists. Bazarbay Serekeev's portraits, landscapes, still lifes and near-abstract compositions (1984–2017) come from the family archive, along with his sketches of Karakalpak headdresses, shown for the first time; Bakhtiyar Serekeev shows experimental work, including his Berlin series Angel. The title refers to the curved willow poles that hold up the dome of a Karakalpak yurt.",
         meta="Tue–Fri 11:00–19:00, Sat 12:00–20:00.",
         p="Free", img=AF + "2026/12/d59b0ac1a813d64a7657808bbb833f1a_m.webp",
         badges=[("Free", "free")], f=["long", "free"]),
    dict(t="Springs. Incidents — Serik Kuttimuratov", v="kinoxona", until="2027-02-01", **{"from": "2026-12-05"},
         u="https://www.afisha.uz/ru/exhibitions/2026/12/04/prujinki", btn="Details (RU)",
         d="Drawings by the Karakalpak artist Serik Kuttimuratov of passing scenes from everyday life in Nukus: a bazaar queue, traders' gestures, two neighbours arguing, friends fooling about, a favourite band on stage. He draws with whatever is to hand (ballpoint pen, felt-tip, acrylic) in a looping, spring-like line.",
         p="Free", img=AF + "2026/12/08978b8faf292c8aa85d0a299dbab782_m.webp",
         badges=[("Free", "free")], f=["long", "free"]),
]

# ---------------------------------------------------------------- MUSIC
# Festival of contemporary Uzbek composers, State Conservatory, 24 Nov – 18 Dec 2026.
# Programme sent by Louis on 24 Nov 2026. Free entry, so there is no ticket page; the link goes to the venue map.
# Keep each concert until its date has passed (the build drops past dates), even though no ticket site lists them.
FEST_URL = maps("cons")
FEST_META = ("Part of a festival of music by contemporary Uzbek composers at the State Conservatory, 24 November – 18 December, "
             "organised by the Creative Association of Orchestral and Choral Ensembles. Free entry; latecomers may not be admitted. "
             "The programme may change.")


def fest(t, day, time, hall, desc):
    return dict(t=t, v="cons", vlabel=f"State Conservatory ({hall})", dates=[day], time=time,
                u=FEST_URL, btn="Map", d=desc, meta=FEST_META, p="Free", img=None, ph="Composers festival",
                badges=[("Free", "free")], f=["classical", "festival"])


MUSIC = [
    fest("Sogdiana Chamber Orchestra of Folk Instruments", "2026-12-09", "17:00", "Organ Hall",
         "Concert by the Sogdiana chamber orchestra, which plays Uzbek folk instruments."),
    fest("Evening of symphonic music", "2026-12-10", "16:00", "Grand Hall",
         "Orchestral concert of symphonic works by Uzbek composers."),
    fest("Khabibulla Rakhimov evening", "2026-12-12", "19:00", "Grand Hall",
         "An evening devoted to the music of composer Khabibulla Rakhimov."),
    fest("Music of Oydin Abdullaeva", "2026-12-16", "18:00", "Grand Hall",
         "An evening devoted to the music of composer Oydin Abdullaeva."),
    fest("World premieres — festival closing", "2026-12-18", "19:00", "Grand Hall",
         "Closing concert of the festival, made up of world premieres."),
    dict(t="Vienna Strauss Philharmonie Orchestra", v="panorama", dates=["2026-12-14"], time="18:30",
         u="https://showgo.uz/en/session/1285-vienna-strauss-philharmonie-orchestra-2026",
         d="First Tashkent concert by this Vienna orchestra, founded in 2014, touring with 27 musicians under conductor András Deák. Programme of Mozart, Brahms, Offenbach, Rossini, Kálmán and the Strauss family. About 1 hr 45 min. 7+.",
         p="From 350,000 UZS", img=AF + "2026/09/1a0d594804090e4f91bb27a4fc88e5c2_m.webp", f=["classical"]),
    dict(t="Rachmaninoff, Liszt & Bizet — piano duo", v="cons", vlabel="State Conservatory (Organ Hall)",
         dates=["2026-12-14"], time="18:30",
         u="https://iticket.uz/en/events/concerts/piano-duo-concert",
         d="Ilgiz Royanov and Nikita Stetsenko on two pianos: Liszt's Reminiscences of Don Juan, Rachmaninoff's Suite No. 2 and Symphonic Dances, and Anderson's fantasy on themes from Bizet's Carmen. 12+.",
         p="66,000 UZS", img=IT + "Q9mqrkHFIFsgphIKDOIINNDYDDUVpsHO.png", f=["classical"]),
    dict(t="Shimmering Images — piano duets", v="cons", vlabel="State Conservatory (Small Hall)",
         dates=["2026-12-15"], time="17:00",
         u="https://iticket.uz/en/events/concerts/piano-duo-concert-shimmering-images",
         d="Piano duets by foreign and Uzbek composers, played by Professor Adiba Sharipova and Luiza Kabdurakhmanova. Hosted by writer and critic Yevgeny Abdullaev and musicologist Venera Zakirova. 12+.",
         p="66,000 UZS", img=IT + "NWD7NDGjjyY7iqblIwnLnOBSD7g3TMam.png", f=["classical"]),
    dict(t="Awaiting the New Year — Soloists of Uzbekistan", v="cons", dates=["2026-12-16"], time="19:00",
         u="https://iticket.uz/en/events/concerts/ozhidanie-novogo-goda-kamernyj-orkestr-solisty-uzbekistana",
         d="Seasonal concert by the Soloists of Uzbekistan chamber orchestra under Anvar Raimdzhanov: a fantasy on Tchaikovsky's Nutcracker, Bach's Badinerie, Winter from Piazzolla's Four Seasons, Jenkins's Palladio, Britell's Succession theme, Leroy Anderson's The Typewriter and Plink, Plank, Plunk, Lara's Granada and pieces by Arno Babajanian. 12+.",
         p="66,000–220,000 UZS", img=IT + "3DqXsa5pwRMORoDIxv106MTIszY9sOuR.png", f=["classical"]),
    dict(t="The Nutcracker — Young Talents Chamber Orchestra", v="cons", vlabel="State Conservatory (Grand Hall)",
         dates=["2026-12-24"], time="19:00",
         u="https://iticket.uz/en/events/concerts/shelkunchik-kamernyj-orkestr-yunye-darovaniya",
         d="Christmas Eve concert by the Young Talents chamber orchestra under its artistic director and chief conductor Kirill Chakhlov: the suite from Tchaikovsky's Nutcracker and other seasonal classical pieces. 6+.",
         p="88,000–253,000 UZS", img=IT + "bg0jsd3VgG99O6dYgkr6dvAvuggUjX2N.png", f=["classical"]),
    dict(t="Voice of Modernism — flute music", v="cons", dates=["2026-12-23"], time="19:00",
         u="https://iticket.uz/en/events/concerts/the-voice-of-modernism",
         d="Concert of 20th- and 21st-century flute music: Karg-Elert's Symphonic Canzona, Yuko Uebayashi's Sonata for flute and piano, Casella's Barcarola e scherzo and Lowell Liebermann's Flute Concerto No. 1 with orchestra. 14+.",
         p="66,000 UZS", img=IT + "ZyREqlxTJCYQBoAKbO5TW1wTVUMjJ2uN.png", f=["classical"]),
    dict(t="Candle Fire: Neo × Classic — Bravo Orchestra", v="navoi", dates=["2026-12-14"], time="19:30",
         u="https://showgo.uz/en/session/1477-candle-fire-neo-x-classic",
         d="Candlelit concert by Bravo Orchestra pairing classical pieces by Vivaldi, Mozart, Schubert, Rachmaninoff and Verdi with neoclassical music by Ludovico Einaudi, Gibran Alcocer and Jamie Duffy. About 1 hr 40 min. 5+.",
         p="From 197,000 UZS", img=SG + "2026/11/cropped_20261128005637_kmkq_14-12_Candle_Fire_NEO_x_Classic.jpg",
         pos="center 30%", f=["crossover"]),
    dict(t="Candle Fire: Hogwarts Melody — Bravo Orchestra", v="railway", dates=["2026-12-18"], time="19:30",
         u="https://showgo.uz/en/session/1478-candle-fire-hogwarts-melody",
         d="Bravo Orchestra plays music from the Harry Potter films, including Hedwig's Theme, by candlelight. About 1 hr 40 min. 5+.",
         p="From 197,000 UZS", img=SG + "2026/11/cropped_20261128012742_xaad_Final.jpg",
         pos="center 30%", f=["crossover"]),
    dict(t="Bollywood World — film music concert", v="turkiston", dates=["2026-12-24"], time="19:00",
         u="https://iticket.uz/en/events/concerts/bollywood-dunyosi-2026",
         d="Concert of melodies from well-known Bollywood films, played live with traditional instruments added to the orchestra. Conductor Sherzod Shavrikov. 12+.",
         p="66,000–275,000 UZS", img=None, f=["crossover"]),
    dict(t="Ne Prosto New Year 2.0 — Ne Prosto Orchestra", v="palace", dates=["2026-12-24"], time="19:30",
         u="https://iticket.uz/en/events/concerts/ne-prosto-noviy-god-20",
         d="Ne Prosto Orchestra, conductor Madiyar Toibuldy, plays music from seasonal films, including Home Alone, The Chronicles of Narnia, Frozen, The Polar Express, Rise of the Guardians and Anastasia, plus music from Soviet films and cartoons and seasonal songs by Mariah Carey and ABBA. The organisers may add more films. 6+.",
         p="150,000–800,000 UZS", img=None, f=["crossover"]),
    dict(t="Christmas Songs — Turkiston Chamber Orchestra", v="turkiston", dates=["2026-12-25"], time="19:00",
         u="https://iticket.uz/en/events/concerts/christmas-songs-2026",
         d="The Turkiston Chamber Orchestra and the State Choir Capella perform Christmas music, including Carol of the Bells, God Rest Ye Merry Gentlemen, Silent Night, Jingle Bell Rock, Rockin' Around the Christmas Tree, All I Want for Christmas Is You and Let It Snow, along with Christmas waltzes. All ages.",
         p="66,000–275,000 UZS", img=IT + "TEIGZtHA5qXoDHy4gEsvkqCy3a0r8gZk.png", f=["crossover"]),
    dict(t="Tribute to Andrea Bocelli — National Symphony Orchestra", v="turkiston", dates=["2026-12-11"], time="19:00",
         u="https://iticket.uz/en/events/concerts/posvyashenie-andrea-bocelli",
         d="The National Symphony Orchestra, conductor Boburjon Kurbonaliev, plays instrumental arrangements of songs and arias associated with the Italian tenor Andrea Bocelli. All ages.",
         p="66,000–220,000 UZS", img=IT + "iW1d5uWs5vFuwWe7jKmeyCkAFYxmX5fM.png", f=["crossover"]),
    dict(t="New Year Concert — Tynda Music", v="panorama", dates=["2026-12-12"], time="19:00",
         u="https://iticket.uz/en/events/concerts/novogodnij-koncert2026",
         d="Tynda Music's chamber orchestra plays Christmas and New Year favourites, including Jingle Bells, Let It Snow and White Christmas. 5+.",
         p="150,000–800,000 UZS", img=None, f=["crossover"]),
    dict(t="Anime soundtracks — Turkiston Chamber Orchestra", v="turkiston", dates=["2026-12-13"], time="19:00",
         u="https://iticket.uz/en/events/concerts/anime-saundtrek-koncert",
         d="The Turkiston Chamber Orchestra plays music from anime series and films, including Attack on Titan, Jujutsu Kaisen, Demon Slayer, Naruto, Death Note, Chainsaw Man, One Piece and the films of Hayao Miyazaki. All ages.",
         p="66,000–275,000 UZS", img=IT + "YI4xTfWjWGyIj6yhcoQTSUl3C0GkQcNz.png", f=["crossover"]),
    dict(t="Harry Potter film music — Tynda Music", v="panorama", dates=["2026-12-18"], time="19:00",
         u="https://iticket.uz/en/events/concerts/wizards-of-tynda-music",
         d="Tynda Music's symphony orchestra plays music from the Harry Potter films. About 90 minutes. No entry under 5; children from 5 need their own ticket.",
         p="150,000–800,000 UZS", img=None, f=["crossover"]),
    dict(t="BeL Suono — show for three pianos", v="palace", dates=["2026-12-20"], time="19:30",
         u="https://iticket.uz/en/events/concerts/bel-suono-three-pianos-show",
         d="Moscow piano trio BeL Suono plays its own compositions and arrangements of classical pieces and pop hits on three grand pianos, as a staged show. 6+.",
         p="200,000–1,200,000 UZS", img=None, f=["crossover"]),
    dict(t="Eugene Onegin (Tchaikovsky)", v="navoi", dates=["2026-12-10"], time="19:00",
         u="https://iticket.uz/en/events/theaters-tashkent/pcaikovskii-evgenii-onegin-opera-9545",
         d="Tchaikovsky's opera after Pushkin's novel in verse, about Tatyana's love for Onegin and his rejection of her. 12+.",
         p="55,000–165,000 UZS", img=IT + "3Kt1njIjnIhXWb0BWc7cPcI1PGKhVl47.png", f=["opera"]),
    dict(t="Tosca (Puccini)", v="navoi", dates=["2026-12-13"], time="19:00",
         u="https://iticket.uz/en/events/theaters-tashkent/dzpuccini-toska-opera-9463",
         d="Puccini's opera set in Rome in 1800: the singer Floria Tosca, her lover the painter Cavaradossi, and the police chief Scarpia, who wants her for himself. 6+.",
         p="55,000–165,000 UZS", img=IT + "stA0GhvCMKG3lrU3HfS4iTFammiL1bYD.png", f=["opera"]),
    dict(t="The Queen of Spades (Tchaikovsky)", v="navoi", dates=["2026-12-18", "2026-12-20"], time="19:00",
         u="https://iticket.uz/en/events/theaters-tashkent/premera-pchajkovskij-pikovaya-dama-opera",
         d="Premiere of the Navoi Theatre's new production of Tchaikovsky's opera after Pushkin, about the officer Hermann, who becomes obsessed with learning an old countess's secret of three winning cards. Director Konstantin Kamynin stages it as a mystical psychological thriller. 16+.",
         p="110,000–330,000 UZS", img=IT + "iQ95fpgfSZjt1oF5qcTmBwccrkoktZKr.png",
         badges=[("New production", "new")], f=["opera"]),
    dict(t="Toki Telpak-Furushon — Meros ensemble", v="ilkhom", dates=["2026-12-08"], time="19:00",
         u="https://ilkhom.com/events/muzykalno-tvorcheskij-vecher-fleshbeki/", btn="Details & tickets",
         d="Meros combines Central Asian traditional music with jazz improvisation, classical writing and electronics, and builds each programme around a historic building in Uzbekistan; this one takes the Toki Telpak-Furushon trading dome in Bukhara. With Yasmina Omar-Mun (vocals), Mamurjon Pulatov (vocals, sato, dutar), Sherzod Nazarov (doira, percussion), Sanjar Nafikov (keyboards) and Sukhrob Nazimov (winds, electronics). 1 hr 30 min, 14+.",
         p="170,000–210,000 UZS", img=None, ph="Ilkhom", f=["jazz"]),
    dict(t="Frank Sinatra tribute — Philharmonic Jazz Orchestra", v="turkiston", dates=["2026-12-18"], time="19:00",
         u="https://iticket.uz/en/events/concerts/koncert-frank-sinatra",
         d="The State Philharmonic's jazz orchestra plays a programme of songs associated with Frank Sinatra, from the swing era onwards. All ages.",
         p="66,000–275,000 UZS", img=None, f=["jazz"]),
    dict(t="Sina Bathaie — White Lotus World Tour", v="yunusobod", dates=["2026-12-20"], time="19:00",
         u="https://showgo.uz/en/session/1399-sina-bathaie-white-lotus-world-tour-2026-tashkent",
         d="Iranian-Canadian musician and producer who combines Persian instruments such as the oud with electronic music. About 1 hr 30 min; doors open at 18:00. 12+.",
         p="From 150,000 UZS", img=None, f=["jazz"]),
    dict(t="December Rhapsody — organ and voice", v="cons", vlabel="State Conservatory (Organ Hall)",
         dates=["2026-12-18"], time="19:00",
         u="https://iticket.uz/en/events/cultural-events/dekabrskaya-rapsodiya",
         d="Organ and vocal concert with organist Bobir Mirsaidov and soprano Birdona Mirsaidova, a soloist of the Navoi Theatre. The programme includes Bach's Toccata and Fugue in D minor, Handel's aria Lascia ch'io pianga, the Ave Maria attributed to Caccini, and works by Vivaldi, Villa-Lobos, Franck and Georgy Mushel. 12+.",
         p="110,000–165,000 UZS", img=IT + "kxw499x7uT8rgaBvHP1eRueCHbaiEpv3.png", f=["classical"]),
    dict(t="Evening of Great Classics — student symphony orchestra", v="cons", dates=["2026-12-19"], time="19:00",
         u="https://www.afisha.uz/ru/concerts/2026/12/03/symphony-concert", btn="Details (RU)",
         d="The Conservatory's student symphony orchestra plays Tchaikovsky's Violin Concerto and Beethoven's Symphony No. 4.",
         p="60,000 UZS", img=AF + "2026/12/8afe9e4b9cffa9fe163d3218e047e4bb_m.webp", f=["classical"]),
    dict(t="An Evening of Music and Feeling — piano concert", v="cons", dates=["2026-12-22"], time="18:30",
         u="https://www.afisha.uz/ru/concerts/2026/12/03/piano-music", btn="Details (RU)",
         d="Piano concert by Professor Elmira Mirkasymova's class: works by Shostakovich, Grieg, Chopin, Brahms, Debussy, Rachmaninoff and Scriabin, Glinka's The Lark and the suite from Tchaikovsky's Nutcracker.",
         p="60,000 UZS", img=AF + "2026/12/6a2e13fd8d320ad875d219a8872985b0_m.webp", f=["classical"]),
    dict(t="A Magical Night — piano, violin, cello and organ", v="cons", dates=["2026-12-25"], time="19:00",
         u="https://www.afisha.uz/ru/concerts/2026/12/01/a-magical-night", btn="Details (RU)",
         d="Evening of classical pieces, romantic melodies and music from the Harry Potter films, played by Nikita Stetsenko (piano), Yaroslav Nikitin (violin), Alexander Denisenko (cello) and Bobir Mirsaidov (organ).",
         p="60,000 UZS", img=AF + "2026/12/fd4154901f57d89e43f792f4713a915b_m.webp", f=["crossover"]),
    dict(t="Holiday concert — symphony orchestra at Theatre+", v="tplus", dates=["2026-12-27"], time="18:00",
         u="https://www.afisha.uz/ru/concerts/2026/12/02/holiday-concert", btn="Details (RU)",
         d="Chamber-sized holiday concert of popular classics and winter music: excerpts from Tchaikovsky's Nutcracker, the Radetzky March and the Tritsch-Tratsch Polka, Leroy Anderson's The Typewriter and Fiddle-Faddle, Arturo Márquez's Danzón, Bernstein's Mambo and a waltz by Shostakovich.",
         p="50,000–250,000 UZS", img=AF + "2026/12/ec2482e789feb70057f8b3274aacee0d_m.webp", f=["crossover"]),
]

# ---------------------------------------------------------------- THEATRE & FILM
CM = "https://cinematica.uz/uploads/movies/"
CM_META = "English-language screenings in 2D, no subtitles. Showtimes are published a few days before."
CM_PRICE = "35,000–70,000 UZS (standard halls)"
THEATRE = [
    dict(t="Focker In-Law", v="cinematica", opens="2026-12-03", runs_to="2026-12-09",
         u="https://cinematica.uz/movies/1109", btn="Details",
         d="Comedy directed by John Hamburg, the fourth film in the Meet the Parents series: Henry, son of Greg and Pam Focker, decides to marry a strong-willed woman who seems to be his complete opposite. Cast includes Robert De Niro, Ben Stiller and Ariana Grande. 1 hr 55 min, 14+.",
         meta="In English in 2D, no subtitles. Showtimes: 19:05 and 21:30 daily until 9 December (Hall 1).",
         p="60,000–70,000 UZS", img=None, ph="Cinematica",
         badges=[("In English", "eng")], f=["film"]),
    dict(t="Tashkent Speaks — audio walk", v="anhor", range=["2026-12-08", "2026-12-31"],
         u="https://iticket.uz/en/events/cultural-events/walk-around-tashkent-tashkent-speaks",
         d="Audio performance on foot. Wearing headphones, the group walks 3.5 km from the Ankhor canal past the specialists' houses, along Navoi Street, across Mustaqillik Square and past the Romanov Palace, the History Museum and the Navoi Theatre to the Lotte Hotel, listening to a soundtrack built from the stories and voices of Tashkent residents. 1 hr 40 min, 7+.",
         meta="Daily at 10:00 and 17:00, except 9 and 11 December. Audio in Russian or English; for English, tell the organisers by phone when booking. Tickets can't be moved to another date.",
         p="180,000 UZS", img=IT + "XxizwrWEjnHxlewjdrRrZj4Ulkuv4cXp.png", ph="Audio walk",
         badges=[("English on request", "eng")], f=["stage"]),
    dict(t="Underground Girls", v="ilkhom", dates=["2026-12-09"], time="19:00",
         u="https://ilkhom.com/events/podpolnye-devochki-eng-subs/", btn="Details & tickets",
         d="Production by Polish director Jakub Skrzywanek, drawing on Jenny Nordberg's book The Underground Girls of Kabul and on interviews with Afghan women who left the country or stayed after August 2021. It looks at freedom and the denial of women's rights. 1 hr 15 min, 16+.",
         meta="Performed in Russian with English surtitles.",
         p="280,000–330,000 UZS", img=AF + "2026/11/5f70c8ec1353aa8068e47ade77dc628f_m.webp", ph="Ilkhom",
         badges=[("English surtitles", "eng")], f=["stage"]),
    dict(t="Seven Moons", v="ilkhom", dates=["2026-12-13"], time="19:00",
         u="https://ilkhom.com/events/sem-lun-eng-subs/", btn="Details & tickets",
         d="Sufi parable after Alisher Navoi about a shah who loses everything through pride. Directed by Vladimir Pankov with the Moscow studio SounDrama, combining Eastern music and dance with Western rhythms. 1 hr 45 min, 16+.",
         meta="Performed in Russian with English surtitles.",
         p="280,000–330,000 UZS", img=AF + "2026/11/02b0b9a0fbbc9023cd50372e66b39b01_m.webp", ph="Ilkhom",
         badges=[("English surtitles", "eng"), ("Live music", "")], f=["stage"]),
    dict(t="Houston, We Have a Problem — comedy in English", v="sahna", dates=["2026-12-11"], time="19:00",
         u="https://www.afisha.uz/ru/standup/2026/11/25/houston-dek", btn="Details (RU)",
         d="Interactive comedy show: audience members bring their real-life problems and the comedians take them apart, partly improvised. Hosted by Abdurakhim Mansurov and Khayotullo Ismailov, with guest Barno Mukimova.",
         meta="Performed in English.",
         p="70,000 UZS", img=AF + "2026/11/a7dd37d506d02affb47e9e28d8e9f2c5_m.webp", ph="Stand-up",
         badges=[("In English", "eng")], f=["stage"]),
    dict(t="BAD TALKS — improv comedy in English", v="sahna", dates=["2026-12-17"], time="19:00",
         u="https://www.afisha.uz/ru/standup/2026/11/25/badtalks", btn="Details (RU)",
         d="Comedy show in which audience members perform: each volunteer draws a random topic and answers on stage in English, while mock IELTS examiners interrupt, tease and give a score. No preparation; hosted by Abdurakhim Mansurov and Khayotullo Ismailov.",
         meta="Performed in English (a little Uzbek is allowed).",
         p="30,000 UZS", img=AF + "2026/11/7df5594a4c5f65c33a16a839135287b9_m.webp", ph="Stand-up",
         badges=[("In English", "eng")], f=["stage"]),
    dict(t="Out of Order (Ray Cooney)", v="holidayinn", dates=["2026-12-26"], time="18:00",
         u="https://iticket.uz/en/events/theaters-tashkent/playout-of-order",
         d="Ray Cooney's Olivier Award-winning farce: a British politician's secret rendezvous in a London hotel goes wrong after an unexpected discovery in the room, and every attempt at a cover-up makes things worse. Staged by an independent Tashkent company that performs comedy in English; this production opened in August 2026. About 1 hr 30 min, 16+.",
         meta="Performed in English.",
         p="75,000 UZS", img=IT + "Dp5VVa67UEWdqKyWQvsaIRjafHc7E62i.png", ph="Theatre",
         badges=[("In English", "eng"), ("Few seats left", "hot")], f=["stage"]),
]

# ---------------------------------------------------------------- DANCE
DANCE = [
    dict(t="In Our Hearts — ballet evening in memory of Guli Khamraeva", v="navoi", dates=["2026-12-12"], time="19:00",
         u="https://iticket.uz/en/events/theaters-tashkent/vecer-posviashhennyi-pamiati-narodnoi-artistki-uzbekistana-guli-xamraevoi-v-nasix-serdcax-10074",
         d="Memorial evening for Guli Khamraeva, People's Artist of Uzbekistan, ballerina and dramatic actress. The programme is made up of scenes and excerpts from The Fountain of Bakhchisarai, Don Quixote, The Poem of Two Hearts, The Amulet of Love, Carmen Suite and other choreographic tributes. 12+.",
         p="70,000–200,000 UZS", img=IT + "HFeQ6Mb4jiCy2kdIOK3WzawfKHf8gEqc.png", f=["ballet"]),
    dict(t="The Legend of Romeo and Juliet — flamenco show", v="rusdrama", dates=["2026-12-08"], time="19:00",
         u="https://showgo.uz/en/session/1378-romeo-juliet-romeo-i-dzhuletta-legendarnaia-istoriia-liubvi-rasskazannaia-na-iazyke-tantsa-flamenko-shou",
         d="The Spanish company Flamenco Live tells Shakespeare's story through flamenco dance, with live guitar and singing. About 1 hr 30 min.",
         p="From 150,000 UZS", img=SG + "2026/10/cropped_20261022140800_gmed_FLAMENCO_2026__10801350.jpg",
         pos="center 30%", ph="Flamenco", f=["flamenco"]),
    dict(t="Snow White and the Seven Dwarfs — children's ballet", v="navoi", dates=["2026-12-13"], time="12:00",
         u="https://iticket.uz/en/events/theaters-tashkent/kxacaturian-belosnezka-i-sem-gnomov-detskii-balet-10069",
         d="Daytime children's ballet to music by K. Khachaturian, based on the Brothers Grimm fairy tale. 3+.",
         p="55,000–110,000 UZS", img=IT + "f5A2F5uSKrjZAlvCA5uY4SsxWj8krfNg.png",
         badges=[("Family", "")], f=["ballet", "family"]),
    dict(t="The Nutcracker (Tchaikovsky)", v="turkiston", dates=["2026-12-16", "2026-12-17"], time="19:00",
         u="https://iticket.uz/en/events/concerts/skazochnyj-balet-shelkunchik",
         d="Tchaikovsky's Christmas ballet in two acts, after Petipa's libretto, in a 1 hr 30 min version, performed by the Theatre of Classical Ballet with guest dancers from St Petersburg. 7+.",
         meta="Danced to recorded music. ShowGo has sold out its allocation; iTicket still has tickets for both dates.",
         p="150,000–400,000 UZS", img=IT + "icqYvDlM3X6tdVY1povQOwr1cTN1Gapz.png",
         badges=[("Family", "")], f=["ballet", "family"]),
    dict(t="Peter Pan — children's ballet", v="navoi",
         dates=["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27", "2026-12-29", "2026-12-30"], time="12:00",
         u="https://iticket.uz/en/events/theaters-tashkent/premiere-s-mukhammedov-peter-pan-childrens-ballet",
         d="Premiere of a new children's ballet by S. Mukhammedov, after J. M. Barrie's story of Peter Pan and the journey to Neverland. Six daytime performances. 3+.",
         p="77,000–220,000 UZS", img=IT + "PHXheJc92nV1eDUx7dpROPE0LcsOVcLd.png",
         badges=[("New production", "new"), ("Family", "")], f=["ballet", "family"]),
    dict(t="The Nutcracker — Navoi Theatre", v="navoi",
         dates=["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27", "2026-12-29", "2026-12-30"], time="19:00",
         u="https://iticket.uz/en/events/theaters-tashkent/p-tchaikovsky-the-nutcracker-ballet",
         d="The Navoi Theatre's staging of Tchaikovsky's ballet after E. T. A. Hoffmann's tale of Clara and the Nutcracker, with the Waltz of the Flowers and the Dance of the Snowflakes. Six evening performances. iTicket lists it as 12+.",
         p="110,000–330,000 UZS", img=IT + "2605hXh4ScXlCeb3ugSZamqB6i5WIfbA.png", f=["ballet"]),
    dict(t="Swan Lake — Russian Ballet (Moscow)", v="palace", dates=["2026-12-26"], time="19:30",
         u="https://iticket.uz/en/events/concerts/oqqush-koli",
         d="Tchaikovsky's ballet performed by the Moscow State Academic Theatre Russian Ballet, artistic director Vyacheslav Gordeev. 6+.",
         p="40,000–800,000 UZS", img=IT + "8qEVIcbjaXQBk2qf4P6Ss2LY4cig8FKv.png", f=["ballet"]),
    dict(t="The Nutcracker — Russian Ballet (Moscow)", v="palace", dates=["2026-12-27"], time="13:30 & 16:00",
         u="https://iticket.uz/en/events/concerts/shelkunchik2027",
         d="Tchaikovsky's Christmas ballet performed by the Moscow State Academic Theatre Russian Ballet, artistic director Vyacheslav Gordeev. Two daytime performances. 6+.",
         p="40,000–450,000 UZS", img=IT + "ncZVmeeyVZ7xmxq1XzCao6Mutk0SMdHM.png",
         badges=[("Family", "")], f=["ballet", "family"]),
]

# ---------------------------------------------------------------- SPORT
SPORT = [
    dict(t="Pakhtakor vs Tractor — AFC Champions League Elite", v="pakhtakor", dates=["2026-12-07"], time="18:45",
         u="https://iticket.uz/en/events/sport/pakhtakor-vs-tractor",
         d="Round 6 of the AFC Champions League Elite: Pakhtakor host the Iranian club Tractor, from Tabriz. 7+.",
         meta="E-tickets appear only in the iTicket app; paper tickets are sold at the iTicket desks at Humo Arena and at iTicket's head office.",
         p="100,000–500,000 UZS", img=IT + "UN6aArFVSRnsIMCzObXfrxxKcnJdcH5Z.png", ph="Football", f=["football"]),
    dict(t="MANGU 7 — MMA", v="alpomish", dates=["2026-12-12"], time="18:00",
         u="https://www.afisha.uz/ru/sport/2026/12/01/mangu7", btn="Details (RU)",
         d="Seventh tournament of the Mangu Professional League: mixed martial arts bouts in the octagon between the league's fighters. 12+.",
         p="120,000–1,500,000 UZS", img=AF + "2026/12/c6f260b0b53f6ae88150fd05699fac3b_m.webp", ph="MMA", f=["combat"]),
    dict(t="A New Era of Champions — professional boxing", v="humo", dates=["2026-12-10"], time="18:00",
         u="https://www.afisha.uz/ru/sport/2026/11/24/boks1012", btn="Details (RU)",
         d="International professional boxing night. Main event: Israil Madrimov of Uzbekistan, former WBA super-welterweight world champion, against Seymur Isaev of Azerbaijan, with further bouts between Uzbek and foreign boxers. The event was moved here from 30 October.",
         p="From 100,000 UZS", img=None, ph="Boxing", f=["combat"]),
    dict(t="OCTAGON 94: Final Chapter — MMA", v="humo", dates=["2026-12-19"], time="17:00",
         u="https://www.afisha.uz/ru/sport/2026/11/24/octagon-94", btn="Details (RU)",
         d="Last tournament of the season for the OCTAGON mixed martial arts league. The main event is a league title fight (fighters to be announced). Also on the card: Makhir Mamedov vs Shokhasan Mirzamatov (third fight), Dastan Malik vs Khikmatillo Abdullaev, and a rematch between Jonibek Jabborov and Anvar Goyubov. 12+.",
         meta="iTicket has taken down its page for this event; Afisha still lists it with these prices.",
         p="50,000–700,000 UZS", img=AF + "2026/11/2c3e92fa596588d101e85a5bd62a4c72_m.webp", ph="MMA", f=["combat"]),
]

PAGES = [
    ("art", "Art", "Exhibition", [("free", "Free entry"), ("closing", "Closing in the next 30 days"), ("long", "Running longer")], ART),
    ("music", "Music", "Music", [("classical", "Classical"), ("opera", "Opera"), ("crossover", "Film & crossover"),
                                 ("jazz", "Jazz, rock & world"), ("festival", "Uzbek composers festival")], MUSIC),
    ("theatre", "Theatre & Film", "Theatre", [("stage", "Stage"), ("film", "Film"), ("family", "Family")], THEATRE),
    ("dance", "Dance", "Ballet", [("ballet", "Ballet"), ("flamenco", "Flamenco"), ("family", "Family")], DANCE),
    ("sport", "Sport", "Sport", [("football", "Football"), ("combat", "Boxing & MMA")], SPORT),
]


# ---------------------------------------------------------------- CALENDAR (day by day, all categories)
CAL_CSS = """
.tel-day{margin:0 0 18px}
.tel-day h3{font-size:1rem;color:var(--tel-navy);margin:0 0 8px}
.tel-day h3{padding:0 0 6px;border-bottom:2px solid var(--tel-line)}
.tel-day h3 .tel-today{display:none;margin-left:8px;background:var(--tel-gold);color:#fff;font-size:.7rem;padding:2px 8px;border-radius:999px;vertical-align:middle}
.tel-day.is-today h3 .tel-today{display:inline-block}
.tel-row{display:grid;grid-template-columns:62px 1fr;gap:10px;padding:8px 0;border-bottom:1px solid var(--tel-line)}
.tel-row:last-child{border-bottom:0}
.tel-row[hidden],.tel-day[hidden]{display:none}
.tel-time{font-size:.85rem;font-weight:700;color:var(--tel-navy);padding-top:1px}
.tel-row .tel-title{font-size:.95rem;margin:0 0 3px}
.tel-row .tel-badge{display:inline-block;margin-left:6px;vertical-align:1px;box-shadow:none;background:var(--tel-chip)}
.tel-row .tel-badge.eng{background:#1d4ed8;color:#fff}
.tel-row .tel-badge.free{background:#15803d;color:#fff}
.tel-row .tel-badge.hot{background:#b91c1c;color:#fff}
.tel-row .tel-badge.new{background:var(--tel-gold);color:#fff}
.tel-line2{font-size:.8rem;color:var(--tel-muted);display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center}
.tel-line2 a{color:var(--tel-gold);text-decoration:none;font-weight:600}
.tel-line2 a:hover{text-decoration:underline}
.tel-cat{font-weight:700;color:var(--tel-ink)}
.tel-cat:before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:5px;background:var(--c,#94a3b8)}
.tel-cat.art{--c:#7c3aed}.tel-cat.music{--c:#1d4ed8}.tel-cat.theatre{--c:#b91c1c}.tel-cat.dance{--c:#db2777}.tel-cat.sport{--c:#15803d}
""".strip()

# Hides days that have passed (Tashkent time) and handles the category tabs.
CAL_JS = """(function(){var r=document.getElementById('tel-calendar');if(!r)return;
var now=new Date(Date.now()+5*36e5).toISOString().slice(0,10);
var days=r.querySelectorAll('.tel-day');for(var i=0;i<days.length;i++){var dd=days[i].getAttribute('data-day');if(dd<now){days[i].remove();}else if(dd===now){days[i].classList.add('is-today');}}
var tabs=r.querySelectorAll('.tel-tab');
function apply(t){var rows=r.querySelectorAll('.tel-row');for(var k=0;k<rows.length;k++){rows[k].hidden=!(t==='all'||rows[k].getAttribute('data-f')===t);}
var groups=r.querySelectorAll('.tel-day');for(var g=0;g<groups.length;g++){groups[g].hidden=!groups[g].querySelector('.tel-row:not([hidden])');}}
for(var i=0;i<tabs.length;i++){tabs[i].addEventListener('click',function(){for(var j=0;j<tabs.length;j++){tabs[j].classList.remove('on');tabs[j].setAttribute('aria-selected','false');}this.classList.add('on');this.setAttribute('aria-selected','true');apply(this.getAttribute('data-f'));});}
apply('all');})();"""

SHORT_RUN_DAYS = 7   # ranges under a week are shown on each day; longer runs are left off the calendar


def cal_row(cat, catname, it, time_txt, extra=""):
    badges = "".join(
        f'<span class="tel-badge {cls}">{esc(txt)}</span>'
        for txt, cls in it.get("badges", [])
        if not txt.startswith("Closes") and not txt.endswith("performances")
    )
    vname = V[it["v"]][0] if it["v"] in V else it["v"]
    vlabel = it.get("vlabel", vname)
    m = maps(it["v"]) if it["v"] in V else None
    venue = (f'<a href="{esc(m)}" target="_blank" rel="noopener" title="Open in Google Maps">📍 {esc(vlabel)}</a>'
             if m else f"<span>📍 {esc(vlabel)}</span>")
    return (f'<div class="tel-row" data-f="{cat}"{extra}><div class="tel-time">{esc(time_txt)}</div><div>'
            f'<h4 class="tel-title"><a href="{esc(it["u"])}" target="_blank" rel="noopener">{esc(it["t"])}</a>{badges}</h4>'
            f'<div class="tel-line2"><span class="tel-cat {cat}">{esc(catname)}</span>{venue}<span>{esc(it["p"])}</span></div>'
            f'</div></div>')


def build_calendar():
    days = {}
    for cat, catname, _label, _tabs, items in PAGES:
        for it in filter(None, (in_window(i) for i in items)):
            if "until" in it or "opens" in it or it.get("cal") is False:
                continue   # exhibitions, Cinematica film runs and items marked cal=False (e.g. the circus run) stay on their own pages only
            elif "range" in it:
                a, b = d(it["range"][0]), d(it["range"][1])
                if (b - a).days >= SHORT_RUN_DAYS:
                    continue   # long runs (e.g. the circus) stay on their own page only
                x = max(a, TODAY)
                while x <= min(b, WINDOW_END):
                    days.setdefault(x.isoformat(), []).append((it.get("time", "99"), cat, catname, it, it.get("time", "")))
                    x += dt.timedelta(days=1)
            else:
                for x in it["dates"]:
                    tt = it.get("times", {}).get(x, it.get("time", ""))
                    days.setdefault(x, []).append((tt or "99", cat, catname, it, tt))
    present = {cat for v in days.values() for _, cat, *_ in v}
    tab_html = '<button class="tel-tab on" data-f="all" role="tab" aria-selected="true">All</button>'
    for cat, catname, *_ in PAGES:
        if cat in present:
            tab_html += f'<button class="tel-tab" data-f="{cat}" role="tab" aria-selected="false">{esc(catname)}</button>'
    day_html = ""
    for day in sorted(days):
        x = d(day)
        rows = "".join(cal_row(cat, catname, it, tt)
                       for _, cat, catname, it, tt in sorted(days[day], key=lambda e: (e[0], e[3]["t"])))
        day_html += (f'<section class="tel-day" data-day="{day}"><h3>{x.strftime("%A")} {x.day} {x.strftime("%B")}'
                     f'<span class="tel-today">Today</span></h3>{rows}</section>')
    title = f"Calendar · {title_range()}"
    snippet = f"""<!-- Tashkent Expat Listings · Calendar · updated {RUN_DATE} -->
<style>
{CSS}
{CAL_CSS}
</style>
<div class="tel" id="tel-calendar">
<div class="tel-head"><h2>{esc(title)}</h2></div>
<div class="tel-tabs" role="tablist">{tab_html}</div>
{day_html}
</div>
<script>{CAL_JS}</script>
"""
    with open(os.path.join(OUT, "calendar.html"), "w", encoding="utf-8") as fh:
        fh.write(snippet)
    return sum(len(v) for v in days.values())


def main():
    out = {}
    for key, name, label, tabs, items in PAGES:
        out[key] = build(key, name, label, tabs, items)
        print(key, len(out[key][2]))
    print("calendar (day entries)", build_calendar())
    manifest = [{"cat": k, "t": it["t"], "u": it["u"], "img": it.get("img")} for k, (_, _, items) in out.items() for it in items]
    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    return out


def build_site(dest="live"):
    """Standalone pages for GitHub Pages, embedded in Google Sites by URL.
    dest="live" writes to the repo root (what the site shows); dest="preview" writes to /preview/."""
    root = os.path.dirname(HERE)
    site = root if dest == "live" else os.path.join(root, "preview")
    os.makedirs(site, exist_ok=True)
    for key, name in [("calendar", "Calendar")] + [(p[0], p[1]) for p in PAGES]:
        snip = open(os.path.join(OUT, f"{key}.html"), encoding="utf-8").read()
        page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} · Tashkent Expat Listings</title>
<style>html,body{{margin:0;background:#fff}}</style>
</head><body>
{snip}
</body></html>
"""
        with open(os.path.join(site, f"{key}.html"), "w", encoding="utf-8") as fh:
            fh.write(page)
    links = '<li><a href="calendar.html">Calendar</a></li>' + "".join(f'<li><a href="{k}.html">{n}</a></li>' for k, n, *_ in PAGES)
    with open(os.path.join(site, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tashkent Expat Listings</title><style>body{{font-family:'Segoe UI',Roboto,Arial,sans-serif;max-width:640px;margin:40px auto;padding:0 16px;color:#1f2937}}h1{{color:#1e3a5f}}a{{color:#1e3a5f}}</style></head>
<body><h1>Tashkent Expat Listings</h1><ul>{links}</ul></body></html>
""")
    if dest == "live":
        open(os.path.join(site, ".nojekyll"), "w").close()
    return site


if __name__ == "__main__":
    import sys
    main()
    print(build_site(sys.argv[1] if len(sys.argv) > 1 else "live"))
